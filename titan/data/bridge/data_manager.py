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
            else:
                # Fetch from MT5
                mt5_tf = get_mt5_timeframe(tf_str)
                candles = self.mt5.get_candles(symbol, mt5_tf, count)
                candles_by_tf[tf_str] = candles

                # Cache result
                await self.cache.set(cache_key, candles.tolist(), ttl_seconds=60)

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
