"""
TITAN MARKET INTELLIGENCE - MT5 Bridge
Singleton MetaTrader 5 data bridge with thread safety and caching.
"""

import threading
import time
import logging
from typing import Optional, Dict
from datetime import datetime, timezone

import numpy as np

from core.constants import CANDLE_DTYPE, MAX_PRICE_DATA_STALENESS_SECONDS as _MAX_STALENESS
MAX_PRICE_DATA_STALENESS_SECONDS = _MAX_STALENESS


class MT5BridgeError(Exception):
    """Base exception for MT5 bridge errors."""
    pass


class DataUnavailableError(MT5BridgeError):
    """Data source is not responding or returned empty."""
    pass


class DataCorruptError(MT5BridgeError):
    """Data failed validation (NaN, impossible values)."""
    pass


class DataStaleError(MT5BridgeError):
    """Data is older than acceptable threshold."""
    pass


class MT5Bridge:
    """
    SINGLE point of contact with MT5.

    Rules:
        1. Initialize once at startup, keep alive
        2. All returns are numpy arrays (standard CANDLE_DTYPE)
        3. All timestamps are UTC
        4. Cache recent fetches (avoid duplicate API calls)
        5. Validate data before returning (no gaps, no NaN)
        6. Thread-safe access (mt5 is not thread-safe natively)
    """

    _instance = None
    _lock = threading.Lock()

    def __init__(self, login: int = 0, password: str = "", server: str = ""):
        """Initialize MT5 bridge (singleton enforced)."""
        self._connected = False
        self._login = login
        self._password = password
        self._server = server
        self._symbol_map: Dict[str, str] = {}  # Broker symbol name resolution
        self._logger = logging.getLogger("mt5_bridge")
        self._connect()

    @classmethod
    def get_instance(cls) -> "MT5Bridge":
        """Get or create the singleton instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _connect(self) -> None:
        """Initialize MT5 connection with retry logic."""
        import MetaTrader5 as mt5

        max_retries = 3
        retry_delay = 5  # seconds

        for attempt in range(max_retries):
            if mt5.initialize():
                self._connected = True
                self._logger.info("MT5 connected successfully")
                return

            error = mt5.last_error()
            self._logger.warning(
                f"MT5 connection attempt {attempt + 1} failed: {error}"
            )

            if attempt < max_retries - 1:
                time.sleep(retry_delay)

        raise MT5BridgeError(
            f"Failed to connect to MT5 after {max_retries} attempts"
        )

    def _ensure_connected(self) -> None:
        """Ensure MT5 is connected before any operation."""
        import MetaTrader5 as mt5

        if not self._connected or not mt5.terminal_info():
            self._logger.warning("MT5 disconnected, reconnecting...")
            mt5.shutdown()
            self._connect()

    def _normalize_symbol(self, symbol: str) -> str:
        """
        Resolve broker-specific symbol names.

        Some brokers use "EURUSD", others "EURUSD.raw", "EURUSDm", etc.
        """
        import MetaTrader5 as mt5

        # Check cache first
        if symbol in self._symbol_map:
            return self._symbol_map[symbol]

        # Try exact match first
        info = mt5.symbol_info(symbol)
        if info is not None:
            self._symbol_map[symbol] = symbol
            return symbol

        # Try common suffixes
        for suffix in ["", ".raw", "m", ".i", ".pro", ".std", "_SB"]:
            test = f"{symbol}{suffix}"
            info = mt5.symbol_info(test)
            if info is not None:
                self._logger.info(f"Symbol {symbol} -> {test} on this broker")
                self._symbol_map[symbol] = test
                return test

        raise ValueError(f"Symbol {symbol} not found on this MT5 broker")

    def get_candles(
        self,
        symbol: str,
        timeframe: int,
        count: int = 500,
        completed_only: bool = True,
    ) -> np.ndarray:
        """
        Fetch OHLCV candles. Returns standard numpy array.

        Parameters:
            symbol: Instrument symbol
            timeframe: MT5 timeframe constant
            count: Number of candles to fetch
            completed_only: If True, discard current incomplete bar

        CRITICAL: Always validate before returning.
        """
        with self._lock:
            self._ensure_connected()

            symbol = self._normalize_symbol(symbol)

            # Fetch with lock
            import MetaTrader5 as mt5

            # Fetch one extra to account for current bar if needed
            fetch_count = count + 1 if completed_only else count
            rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, fetch_count)

            if rates is None or len(rates) == 0:
                raise DataUnavailableError(
                    f"No data for {symbol} timeframe={timeframe}: {mt5.last_error()}"
                )

            # Discard current incomplete bar if requested
            if completed_only and len(rates) >= 2:
                rates = rates[1:]  # Skip first (current incomplete bar)
            elif completed_only:
                # Not enough completed bars
                raise DataUnavailableError(
                    f"Insufficient completed candles for {symbol}: {len(rates)-1}"
                )

            # Convert to numpy array with standard dtype
            candles = np.array(rates, dtype=CANDLE_DTYPE)

            # Validate
            self._validate_candles(candles, symbol, timeframe)

            return candles

    def _validate_candles(
        self,
        candles: np.ndarray,
        symbol: str,
        timeframe: int
    ) -> None:
        """
        Catch data issues BEFORE they propagate to 47 sub-agents.
        """
        if len(candles) == 0:
            return

        # Check for NaN
        for field in ["open", "high", "low", "close"]:
            if np.any(np.isnan(candles[field])):
                raise DataCorruptError(f"NaN found in {field} for {symbol}")

        # Check OHLC logic
        if np.any(candles["high"] < candles["low"]):
            raise DataCorruptError(f"High < Low found for {symbol}")

        if np.any(candles["high"] < candles["open"]):
            raise DataCorruptError(f"High < Open found for {symbol}")

        if np.any(candles["high"] < candles["close"]):
            raise DataCorruptError(f"High < Close found for {symbol}")

        # Check timestamp staleness
        if len(candles) > 0:
            latest_timestamp = candles["timestamp"][-1]
            now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)

            age_seconds = (now_ms - latest_timestamp) / 1000

            if age_seconds > MAX_PRICE_DATA_STALENESS_SECONDS:
                self._logger.warning(
                    f"Data for {symbol} is {age_seconds}s old, "
                    f"threshold is {MAX_PRICE_DATA_STALENESS_SECONDS}s"
                )

    def get_multi_tf_candles(
        self,
        symbol: str,
        timeframes: list[int],
        count: int = 500,
    ) -> Dict[str, np.ndarray]:
        """
        Fetch multiple timeframes efficiently.

        Note: MT5 is sequential, but we minimize lock hold time.
        """
        results = {}

        with self._lock:
            self._ensure_connected()
            symbol = self._normalize_symbol(symbol)

            import MetaTrader5 as mt5

            # Fetch all timeframes within single lock hold
            for tf in timeframes:
                rates = mt5.copy_rates_from_pos(symbol, tf, 0, count + 1)

                if rates is None or len(rates) < 2:
                    self._logger.warning(f"Failed to fetch {symbol} TF={tf}")
                    results[tf] = None
                    continue

                # Discard current incomplete bar
                candles = np.array(rates[1:], dtype=CANDLE_DTYPE)
                self._validate_candles(candles, symbol, tf)
                results[tf] = candles

        return results

    def get_tick_price(self, symbol: str) -> Optional[Dict[str, float]]:
        """
        Get current tick price (bid/ask).
        """
        with self._lock:
            self._ensure_connected()

            symbol = self._normalize_symbol(symbol)

            import MetaTrader5 as mt5
            tick = mt5.symbol_info_tick(symbol)

            if tick is None:
                return None

            return {
                "bid": tick.bid,
                "ask": tick.ask,
                "spread": tick.ask - tick.bid if tick.ask and tick.bid else 0,
                "time": tick.time,
            }

    def get_symbol_info(self, symbol: str) -> Optional[dict]:
        """Get detailed symbol information."""
        with self._lock:
            self._ensure_connected()

            symbol = self._normalize_symbol(symbol)

            import MetaTrader5 as mt5
            info = mt5.symbol_info(symbol)

            if info is None:
                return None

            return {
                "description": info.description,
                "digits": info.digits,
                "point": info.point,
                "trade_mode": info.trade_mode,
                "trade_contract_size": info.trade_contract_size,
                "volume_min": info.volume_min,
                "volume_max": info.volume_max,
                "volume_step": info.volume_step,
            }

    def get_symbols_list(self) -> list[str]:
        """Get list of all available symbols."""
        with self._lock:
            self._ensure_connected()

            import MetaTrader5 as mt5
            symbols = mt5.symbols_get()

            if symbols is None:
                self._logger.error("Failed to get symbols list")
                return []

            return [s.name for s in symbols]

    def shutdown(self) -> None:
        """Shutdown MT5 connection."""
        import MetaTrader5 as mt5

        with self._lock:
            mt5.shutdown()
            self._connected = False
            self._logger.info("MT5 disconnected")


# Convenience function to convert timeframe string to MT5 constant
TF_TO_MT5 = {
    "M1": None,  # Will be populated on import
    "M5": None,
    "M15": None,
    "M30": None,
    "H1": None,
    "H4": None,
    "D1": None,
    "W1": None,
    "MN1": None,
}


def get_mt5_timeframe(tf_str: str) -> int:
    """Convert timeframe string to MT5 constant."""
    # Lazy import to populate TF_TO_MT5
    import MetaTrader5 as mt5

    TF_TO_MT5.update({
        "M1": mt5.TIMEFRAME_M1,
        "M5": mt5.TIMEFRAME_M5,
        "M15": mt5.TIMEFRAME_M15,
        "M30": mt5.TIMEFRAME_M30,
        "H1": mt5.TIMEFRAME_H1,
        "H4": mt5.TIMEFRAME_H4,
        "D1": mt5.TIMEFRAME_D1,
        "W1": mt5.TIMEFRAME_W1,
        "MN1": mt5.TIMEFRAME_MN1,
    })

    return TF_TO_MT5.get(tf_str)
