"""
TITAN MARKET INTELLIGENCE - Enumerations
Central enum definitions for type safety and IDE autocomplete.
"""

from enum import Enum


class Verdict(str, Enum):
    """Analysis verdict categories."""
    STRONG_BULLISH = "STRONG_BULLISH"
    BULLISH = "BULLISH"
    LEAN_BULLISH = "LEAN_BULLISH"
    NEUTRAL = "NEUTRAL"
    LEAN_BEARISH = "LEAN_BEARISH"
    BEARISH = "BEARISH"
    STRONG_BEARISH = "STRONG_BEARISH"

    @property
    def numeric(self) -> float:
        """Convert verdict to numeric score for consensus calculation."""
        return {
            self.STRONG_BULLISH: 2.0,
            self.BULLISH: 1.0,
            self.LEAN_BULLISH: 0.5,
            self.NEUTRAL: 0.0,
            self.LEAN_BEARISH: -0.5,
            self.BEARISH: -1.0,
            self.STRONG_BEARISH: -2.0,
        }[self]


class AssetClass(str, Enum):
    """Asset/instrument class classifications."""
    FOREX = "FOREX"
    STOCK = "STOCK"
    COMMODITY = "COMMODITY"
    INDEX = "INDEX"
    CRYPTO = "CRYPTO"


class Timeframe(str, Enum):
    """Timeframe constants."""
    M1 = "M1"
    M5 = "M5"
    M15 = "M15"
    M30 = "M30"
    H1 = "H1"
    H4 = "H4"
    D1 = "D1"
    W1 = "W1"
    MN1 = "MN1"

    @property
    def minutes(self) -> int:
        """Convert timeframe to minutes."""
        return {
            self.M1: 1,
            self.M5: 5,
            self.M15: 15,
            self.M30: 30,
            self.H1: 60,
            self.H4: 240,
            self.D1: 1440,
            self.W1: 10080,
            self.MN1: 43200,
        }[self]

    @property
    def mt5_value(self) -> int:
        """Convert to MT5 timeframe constant."""
        # Lazy import to avoid MT5 dependency at module level
        import MetaTrader5 as mt5
        return {
            self.M1: mt5.TIMEFRAME_M1,
            self.M5: mt5.TIMEFRAME_M5,
            self.M15: mt5.TIMEFRAME_M15,
            self.M30: mt5.TIMEFRAME_M30,
            self.H1: mt5.TIMEFRAME_H1,
            self.H4: mt5.TIMEFRAME_H4,
            self.D1: mt5.TIMEFRAME_D1,
            self.W1: mt5.TIMEFRAME_W1,
            self.MN1: mt5.TIMEFRAME_MN1,
        }[self]


class ScanType(str, Enum):
    """Scan type classifications."""
    PULSE = "PULSE"
    STANDARD = "STANDARD"
    DEEP = "DEEP"
    STRATEGIC = "STRATEGIC"
    WEEKLY = "WEEKLY"
    EMERGENCY = "EMERGENCY"


class RecStatus(str, Enum):
    """Recommendation lifecycle statuses."""
    ACTIVE = "ACTIVE"
    TARGET_HIT = "TARGET_HIT"
    INVALIDATED = "INVALIDATED"
    EXPIRED = "EXPIRED"
    SUPERSEDED = "SUPERSEDED"
    CANCELLED = "CANCELLED"


class AgentStatus(str, Enum):
    """Agent health statuses."""
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    DOWN = "DOWN"
    STARTING = "STARTING"


class Priority(str, Enum):
    """Message/scan priority levels."""
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Regime(str, Enum):
    """Market regime classifications."""
    TRENDING_UP = "TRENDING_UP"
    TRENDING_DOWN = "TRENDING_DOWN"
    MEAN_REVERTING = "MEAN_REVERTING"
    RANDOM_WALK = "RANDOM_WALK"
    HIGH_VOLATILITY = "HIGH_VOLATILITY"
    COMPRESSION = "COMPRESSION"


class VolRegime(str, Enum):
    """Volatility regime classifications."""
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    EXTREME = "EXTREME"
    COMPRESSION = "COMPRESSION"


class RiskRegime(str, Enum):
    """Risk appetite regime."""
    RISK_ON = "RISK_ON"
    RISK_OFF = "RISK_OFF"
    TRANSITIONAL = "TRANSITIONAL"
    CRISIS = "CRISIS"
