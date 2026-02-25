"""
TITAN MARKET INTELLIGENCE - Market Data Models
Pydantic models for market data structures.
"""

from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, Field
import numpy as np


class Instrument(BaseModel):
    """Trading instrument configuration."""
    symbol: str
    name: str
    asset_class: str  # "FOREX" | "COMMODITY" | "INDEX" | "STOCK" | "CRYPTO"
    pip_value: float
    point_size: float
    digits: int
    spread_avg: float = 0.0
    contract_size: float = 100000.0
    margin_required: float = 0.0
    is_active: bool = True
    sessions: Dict[str, List[int]] = {}  # {session_name: [start_hour, end_hour]}
    tick_value: float = 0.0
    tick_size: float = 0.0
    swap_long: float = 0.0
    swap_short: float = 0.0
    min_lot: float = 0.01
    max_lot: float = 100.0
    lot_step: float = 0.01

    class Config:
        arbitrary_types_allowed = True


class MarketData(BaseModel):
    """Container for market data across multiple timeframes."""
    symbol: str
    timestamp: str = ""
    timestamp_utc: str = ""
    current_price: float = 0.0
    bid: float = 0.0
    ask: float = 0.0
    spread: float = 0.0
    daily_high: float = 0.0
    daily_low: float = 0.0
    daily_open: float = 0.0
    daily_change: float = 0.0
    daily_change_pct: float = 0.0
    volume_24h: float = 0.0
    candles: Dict[str, Any] = {}  # {timeframe: numpy array}
    candles_by_tf: Dict[str, Any] = {}  # alias used by DataManager and sub-agents
    current_session: str = "OFF_SESSION"
    is_market_open: bool = True
    tick_data: List[Dict[str, Any]] = []
    order_book: Optional[Dict[str, Any]] = None
    last_update: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True

    def get_candles(self, timeframe: str) -> Optional[np.ndarray]:
        """Get candles for a specific timeframe."""
        return self.candles_by_tf.get(timeframe) or self.candles.get(timeframe)

    def get_latest_candle(self, timeframe: str) -> Optional[Dict[str, Any]]:
        """Get the most recent candle for a timeframe."""
        candles = self.get_candles(timeframe)
        if candles is not None and len(candles) > 0:
            if isinstance(candles, np.ndarray):
                last = candles[-1]
                return {
                    "open": float(last["open"]),
                    "high": float(last["high"]),
                    "low": float(last["low"]),
                    "close": float(last["close"]),
                    "volume": float(last["volume"]),
                }
            elif isinstance(candles, list) and len(candles) > 0:
                return candles[-1]
        return None


class TickData(BaseModel):
    """Real-time tick data."""
    symbol: str
    timestamp: str
    bid: float
    ask: float
    last: float = 0.0
    volume: float = 0.0
    flags: int = 0


class OrderBookLevel(BaseModel):
    """Single level in order book."""
    price: float
    volume: float
    orders: int = 0


class OrderBook(BaseModel):
    """Order book snapshot."""
    symbol: str
    timestamp: str
    bids: List[OrderBookLevel] = []
    asks: List[OrderBookLevel] = []
    spread: float = 0.0
    mid_price: float = 0.0
    imbalance: float = 0.0  # -1 to 1

    def calculate_imbalance(self, levels: int = 5) -> float:
        """Calculate order book imbalance."""
        bid_volume = sum(level.volume for level in self.bids[:levels])
        ask_volume = sum(level.volume for level in self.asks[:levels])
        total = bid_volume + ask_volume
        if total > 0:
            self.imbalance = (bid_volume - ask_volume) / total
        return self.imbalance


class OHLCV(BaseModel):
    """Single OHLCV candle."""
    timestamp: int  # Unix timestamp
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0
    tick_volume: float = 0.0

    @property
    def body(self) -> float:
        """Candle body size."""
        return abs(self.close - self.open)

    @property
    def range(self) -> float:
        """Candle range (high - low)."""
        return self.high - self.low

    @property
    def is_bullish(self) -> bool:
        """Check if bullish candle."""
        return self.close > self.open

    @property
    def is_bearish(self) -> bool:
        """Check if bearish candle."""
        return self.close < self.open
