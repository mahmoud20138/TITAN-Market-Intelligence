"""
TITAN MARKET INTELLIGENCE - Sub-Agent Output Models
Pydantic models for sub-agent outputs.
"""

from typing import Optional, Literal
from pydantic import BaseModel, Field, validator
from .enums import Timeframe


class OrderBlock(BaseModel):
    """Order Block detected by institutional activity."""
    timeframe: Timeframe
    direction: str  # "BULLISH" | "BEARISH"
    price_high: float
    price_low: float
    grade: str = "C"  # "A" | "B" | "C"
    mitigated: bool = False
    age_candles: int
    fvg_overlap: bool = False
    htf_aligned: bool = False

    @validator("price_high", "price_low")
    def high_above_low(cls, v, values):
        if "price_low" in values and v <= values["price_low"]:
            raise ValueError("price_high must be above price_low")
        return v


class FVG(BaseModel):
    """Fair Value Gap detected in price action."""
    timeframe: Timeframe
    direction: str  # "BULLISH" | "BEARISH"
    price_high: float
    price_low: float
    consequent_encroachment: float  # 50% fill level
    fill_status: str = "OPEN"  # "OPEN" | "PARTIAL" | "FULL" | "INVERSED"
    age_candles: int
    volume_at_gap: Optional[float] = None


class LiquidityLevel(BaseModel):
    """Liquidity level (BSL or SSL) for taking stops."""
    timeframe: Timeframe
    level_type: str  # "BSL" | "SSL"
    price: float
    is_equal: bool = False  # Equal highs/lows
    session: Optional[str] = None  # "ASIAN" | "LONDON" | "NY"
    age_candles: int
    swept: bool = False
    sweep_time: Optional[str] = None


class SwingPoint(BaseModel):
    """Swing high or low point."""
    index: int
    price: float
    point_type: str  # "HIGH" | "LOW"
    timeframe: Timeframe


class WyckoffPhase(BaseModel):
    """Wyckoff schematic phase detection."""
    schematic: str  # "ACCUMULATION" | "DISTRIBUTION" | "RE_ACCUMULATION" | "RE_DISTRIBUTION"
    current_phase: str  # "A" | "B" | "C" | "D" | "E"
    phase_event: str  # Phase specific event
    phase_confidence: float
    volume_confirmed: bool = False
    key_levels: dict = {}
    composite_man_action: str  # "ACCUMULATING" | "DISTRIBUTING" | "NEUTRAL"
    expected_next: str


class VolumeProfileOutput(BaseModel):
    """Volume Profile analysis output."""
    timeframe: Timeframe
    poc: float  # Point of Control
    vah: float  # Value Area High
    val: float  # Value Area Low
    vah_poc_pct: float  # Value Area % of total volume
    hvns: list[float]  # High Volume Nodes
    lvns: list[float]  # Low Volume Nodes
    naked_pocs: list[float]  # Untested POCs
    profile_shape: str  # "P" | "b" | "D" | "B" | "dP" | "Pb"
    delta: str = "NEUTRAL"  # "POSITIVE" | "NEGATIVE" | "NEUTRAL"
    delta_divergence: bool = False
    control_at_poc: str = "NEUTRAL"  # "BUYERS" | "SELLERS" | "NEUTRAL"


# Sub-agent input/output models
class SubAgentInput(BaseModel):
    """Standard input for all sub-agents."""
    symbol: str
    market_data: Optional["MarketData"] = None
    context: Optional["MarketContext"] = None

    @property
    def candles_by_tf(self) -> dict:
        """Convenience accessor delegating to market_data."""
        if self.market_data is None:
            return {}
        return self.market_data.candles_by_tf or {}

    @property
    def current_price(self) -> float:
        """Convenience accessor delegating to market_data."""
        if self.market_data is None:
            return 0.0
        return self.market_data.current_price or 0.0


class OBDetectorInput(BaseModel):
    """Input for Order Block Detector."""
    candles_by_tf: dict[str, "np.ndarray"]  # {timeframe: OHLCV array}
    current_price: float
    min_displacement_atr: float = 1.5
    lookback_bars: int = 50
    max_ob_age_bars: int = 200


class OBDetectorOutput(BaseModel):
    """Output from Order Block Detector."""
    bullish_obs: list[OrderBlock]
    bearish_obs: list[OrderBlock]
    nearest_bullish: Optional[OrderBlock]
    nearest_bearish: Optional[OrderBlock]
    ob_density_score: float


class FVGDetectorInput(BaseModel):
    """Input for FVG Detector."""
    candles_by_tf: dict[str, "np.ndarray"]
    current_price: float
    min_gap_size_pips: float = 3.0
    lookback_bars: int = 100


class FVGDetectorOutput(BaseModel):
    """Output from FVG Detector."""
    open_bullish_fvgs: list[FVG]
    open_bearish_fvgs: list[FVG]
    nearest_unfilled_bullish: Optional[dict]
    nearest_unfilled_bearish: Optional[dict]
    fvg_ob_confluences: list[dict]  # Zones where FVG overlaps OB
    total_open_imbalance: str  # "BULLISH" | "BEARISH" | "NEUTRAL"


class LiquidityMapperInput(BaseModel):
    """Input for Liquidity Mapper."""
    candles_by_tf: dict[str, "np.ndarray"]
    swing_points_by_tf: dict[str, list[SwingPoint]]
    equal_tolerance_pips: float = 5.0


class LiquidityMapperOutput(BaseModel):
    """Output from Liquidity Mapper."""
    bsl_levels: list[float]
    ssl_levels: list[float]
    equal_highs: list[float]
    equal_lows: list[float]
    recent_sweeps: list[dict]
    next_likely_target: Optional[dict]
    liquidity_voids: list[dict]
    sweep_status: str
