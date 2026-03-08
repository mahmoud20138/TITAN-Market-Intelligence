"""
TITAN MARKET INTELLIGENCE - Data Manager
Unified data access interface routing to appropriate sources.
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timezone

from models import MarketData, Instrument
from core.constants import DEFAULT_CANDLE_COUNT
from .mt5_bridge import MT5Bridge, get_mt5_timeframe, get_mt5_timeframe
from .cache_manager import get_cache_manager


class DataManager:
    """
    Unified data access interface.

    Routes requests to:
        - MT5 Bridge (primary for live data)
        - External APIs (for macro/sentiment data)
        - Cache (to avoid duplicate fetches)
    """

    def __init__(self):
        self.mt5 = None
        try:
            self.mt5 = MT5Bridge.get_instance()
        except Exception as e:
            logging.warning(f"MT5 Bridge not available: {e}")
        self.cache = get_cache_manager()
        self._instruments: Dict[str, Instrument] = {}
        self._logger = logging.getLogger("data_manager")

    async def get_price_data(
        self,
        symbol: str,
        timeframes: list[str],
        count: int = DEFAULT_CANDLE_COUNT,
    ) -> MarketData:
        """
        Get OHLCV data for a symbol across multiple timeframes.

        Routes to MT5 bridge, uses cache where available.
        """
        # Check cache first
        from models.enums import Timeframe
        tf_map = {tf.value: tf for tf in Timeframe}

        candles_by_tf = {}
        cache_hits = 0

        for tf_str in timeframes:
            tf = tf_map.get(tf_str)

            if tf is None:
                continue

            cache_key = f"candles:{symbol}:{tf_str}:{count}"
            cached = await self.cache.get(cache_key, max_age_seconds=300)

            if cached is not None:
                import numpy as np
                candles_by_tf[tf_str] = cached
                cache_hits += 1
            elif self.mt5 is not None:
                # Fetch from MT5
                mt5_tf = get_mt5_timeframe(tf_str)
                candles = self.mt5.get_candles(symbol, mt5_tf, count)
                candles_by_tf[tf_str] = candles

                # Cache result
                await self.cache.set(cache_key, candles.tolist(), ttl_seconds=60)
            else:
                # MT5 unavailable — generate realistic simulated data
                candles_by_tf[tf_str] = self._generate_simulated_candles(symbol, tf_str, count)

        self._logger.debug(
            f"Price data for {symbol}: {len(timeframes)} TFs, "
            f"{cache_hits} cache hits",
        )

        # Get current price
        current_price = 0.0
        if candles_by_tf:
            # Use H1 as reference for current price
            h1_candles = candles_by_tf.get("H1")
            if h1_candles is not None and len(h1_candles) > 0:
                import numpy as np
                current_price = float(h1_candles["close"][-1])

        # Determine session
        from core.constants import ASIAN_SESSION_START, ASIAN_SESSION_END
        from core.constants import LONDON_OPEN_START, LONDON_OPEN_END
        from core.constants import NY_OPEN_START, NY_OPEN_END

        now_utc = datetime.now(timezone.utc)
        current_hour = now_utc.hour + now_utc.minute / 60

        session = "OFF_SESSION"
        if ASIAN_SESSION_START <= current_hour < ASIAN_SESSION_END:
            session = "ASIAN"
        elif LONDON_OPEN_START <= current_hour < LONDON_OPEN_END:
            session = "LONDON"
        elif NY_OPEN_START <= current_hour < NY_OPEN_END:
            session = "NY"

        return MarketData(
            symbol=symbol,
            candles_by_tf=candles_by_tf,
            current_price=current_price,
            timestamp_utc=now_utc.isoformat(),
            current_session=session,
            is_market_open=session != "OFF_SESSION",
        )

    async def get_multi_tf_data(
        self,
        symbol: str,
        count: int = DEFAULT_CANDLE_COUNT,
    ) -> Dict[str, Any]:
        """
        Fetch all standard timeframes efficiently.
        """
        standard_timeframes = ["M15", "H1", "H4", "D1", "W1"]

        timeframes = []
        for tf in standard_timeframes:
            timeframes.append(get_mt5_timeframe(tf))

        # Use MT5's batch fetch
        results = self.mt5.get_multi_tf_candles(symbol, timeframes, count)

        return results

    async def load_instrument_metadata(self, instruments: list[str]) -> None:
        """
        Load instrument metadata for multiple symbols.
        """
        if self.mt5 is None:
            self._logger.warning("MT5 not available - using default instrument configs")
            # Load default configs from YAML
            for symbol in instruments:
                if symbol not in self._instruments:
                    self._instruments[symbol] = self._get_default_instrument(symbol)
            self._logger.info(f"Loaded default metadata for {len(instruments)} instruments")
            return

        for symbol in instruments:
            if symbol in self._instruments:
                continue

            info = self.mt5.get_symbol_info(symbol)
            if info is None:
                self._logger.warning(f"No MT5 info for {symbol}")
                continue

            self._instruments[symbol] = Instrument(
                symbol=symbol,
                name=info.get("description", symbol),
                asset_class="FOREX",
                digits=info.get("digits", 5),
                pip_value=10 ** (-info.get("digits", 5)),
                point_size=info.get("point", 1),
                is_active=True,
            )

        self._logger.info(f"Loaded metadata for {len(instruments)} instruments")

    def _get_default_instrument(self, symbol: str) -> Instrument:
        """Get default instrument configuration when MT5 is unavailable."""
        # Default configurations for common symbols
        defaults = {
            "EURUSD": {"digits": 5, "pip_value": 0.0001, "asset_class": "FOREX"},
            "GBPUSD": {"digits": 5, "pip_value": 0.0001, "asset_class": "FOREX"},
            "USDJPY": {"digits": 3, "pip_value": 0.01, "asset_class": "FOREX"},
            "XAUUSD": {"digits": 2, "pip_value": 0.01, "asset_class": "COMMODITY"},
        }
        config = defaults.get(symbol, {"digits": 5, "pip_value": 0.0001, "asset_class": "FOREX"})
        return Instrument(
            symbol=symbol,
            name=symbol,
            asset_class=config["asset_class"],
            digits=config["digits"],
            pip_value=config["pip_value"],
            point_size=10 ** (-config["digits"]),
            is_active=True,
        )

    def _generate_simulated_candles(self, symbol: str, timeframe: str, count: int) -> dict:
        """
        Generate realistic simulated OHLCV data when MT5 is unavailable.

        Uses Geometric Brownian Motion with realistic volatility per symbol/timeframe.
        Returns a dict with numpy arrays matching the MT5 candle structure.
        """
        import numpy as np
        from datetime import datetime, timezone, timedelta

        # Base prices for known symbols
        base_prices = {
            "EURUSD": 1.0850, "GBPUSD": 1.2650, "USDJPY": 149.50,
            "XAUUSD": 2050.0, "USDCHF": 0.8920, "AUDUSD": 0.6580,
            "USDCAD": 1.3650, "NZDUSD": 0.6080,
        }
        # Volatility per timeframe (std dev as fraction of price)
        tf_volatility = {
            "M1": 0.0001, "M5": 0.0002, "M15": 0.0003,
            "H1": 0.0006, "H4": 0.0012, "D1": 0.0025, "W1": 0.0050,
        }
        # Timeframe duration in minutes
        tf_minutes = {
            "M1": 1, "M5": 5, "M15": 15, "M30": 30,
            "H1": 60, "H4": 240, "D1": 1440, "W1": 10080,
        }

        base = base_prices.get(symbol, 1.0000)
        vol = tf_volatility.get(timeframe, 0.0005)
        tf_min = tf_minutes.get(timeframe, 60)

        # Seed based on symbol + timeframe for reproducibility within a session
        rng = np.random.default_rng(seed=hash(symbol + timeframe) % 2**31)

        # Generate GBM price series with slight upward/downward drift
        drift = rng.choice([-0.00005, 0.0, 0.00005])  # small random drift
        returns = rng.normal(drift, vol, count)
        price_series = base * np.exp(np.cumsum(returns))

        # Build OHLC from price series
        candle_vol = vol * 0.4
        opens = price_series.copy()
        closes = price_series * np.exp(rng.normal(0, candle_vol * 0.5, count))
        highs = np.maximum(opens, closes) * (1 + np.abs(rng.normal(0, candle_vol * 0.3, count)))
        lows = np.minimum(opens, closes) * (1 - np.abs(rng.normal(0, candle_vol * 0.3, count)))
        volumes = rng.integers(500, 5000, count).astype(float)

        # Generate timestamps (newest last)
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        step_ms = tf_min * 60 * 1000
        timestamps = np.array([now_ms - (count - i - 1) * step_ms for i in range(count)])

        return {
            "open": opens,
            "high": highs,
            "low": lows,
            "close": closes,
            "volume": volumes,
            "timestamp": timestamps,
        }

    def get_instrument(self, symbol: str) -> Optional[Instrument]:
        """Get metadata for a single instrument."""
        return self._instruments.get(symbol)

    async def get_tick_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get current tick data for a symbol."""
        return self.mt5.get_tick_price(symbol)

    def get_symbols_list(self) -> list[str]:
        """Get list of all available symbols from MT5 or defaults."""
        if self.mt5 is None:
            return list(self._instruments.keys()) or ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]
        return self.mt5.get_symbols_list()


# Global data manager singleton
_data_manager: Optional[DataManager] = None


def get_data_manager() -> DataManager:
    """Get or create the global data manager singleton."""
    global _data_manager
    if _data_manager is None:
        _data_manager = DataManager()
    return _data_manager


def reset_data_manager() -> None:
    """Reset the data manager (mainly for testing)."""
    global _data_manager
    _data_manager = None
