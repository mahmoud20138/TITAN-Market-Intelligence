"""
TITAN MARKET INTELLIGENCE - Recommendation Model
Complete recommendation schema with all fields.
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator
from .enums import (
    Verdict, RecStatus, ScanType, AssetClass,
    Regime, VolRegime, RiskRegime, AgentStatus,
)


class AnalystVerdictDetail(BaseModel):
    """Detailed verdict from a single analyst."""
    verdict: Verdict
    confidence: float = Field(0.5, ge=0.0, le=1.0)
    weight_base: float = 0.1
    weight_adjusted: float = 0.1
    weight_reason: Optional[str] = None
    key_finding: str = ""
    sub_agent_health: Any = ""
    additional_data: Optional[Dict[str, Any]] = None


class Scenario(BaseModel):
    """Bull/Base/Bear scenario."""
    probability: float = Field(..., ge=0.0, le=100.0)
    description: str
    trigger: str
    targets: List[float] = []
    range: Optional[Dict[str, float]] = None
    expected_timeframe: str


class WeightAudit(BaseModel):
    """Audit trail for weight calculations."""
    regime_detected: Regime
    event_proximity: Optional[Dict[str, Any]] = None
    asset_class_adjustments: str = "NONE"
    accuracy_adjustments: Optional[Dict[str, Any]] = None
    total_weight_adjustments_applied: int = 0
    weights_renormalized: bool = True


class ConsensusDetails(BaseModel):
    """Mathematical breakdown of consensus calculation."""
    raw_composite_score: float
    bullish_votes: int
    neutral_votes: int
    bearish_votes: int
    agreement_pct: float
    distribution_type: str  # "UNIMODAL_BULLISH" | "UNIMODAL_BEARISH" | "BIMODAL" | "DISPERSED"
    conviction_matrix_result: str
    confidence_adjustments: List[str] = []
    final_confidence: float


class TimeframeAlignment(BaseModel):
    """Multi-timeframe alignment analysis."""
    monthly: str
    weekly: str
    daily: str
    h4: str
    h1: str
    m15: str
    alignment_score: float
    alignment_interpretation: str


class SystemHealth(BaseModel):
    """Overall system health status."""
    agents_reporting: str  # "10/10"
    sub_agents_healthy: str  # "45/47"
    degraded_sub_agents: List[Dict[str, Any]] = []
    data_freshness: Dict[str, str] = {}
    overall_system_health: str
    confidence_impact_from_health: str = "NONE"


class RecommendationMeta(BaseModel):
    """Metadata about the recommendation."""
    scan_type: ScanType
    processing_time_ms: int = 0
    agents_processing_times: Dict[str, int] = {}
    total_sub_agents_invoked: int = 0
    event_bus_messages_exchanged: int = 0
    llm_narrative_generation_ms: int = 0
    version: str = "TITAN_v1.0"


class RecommendationLifecycle(BaseModel):
    """Lifecycle and tracking for active recommendations."""
    status: RecStatus
    created_at: str
    valid_until: str
    next_review: Optional[str] = None
    review_reason: Optional[str] = None
    auto_expire_conditions: List[str] = []
    supersedes: Optional[str] = None
    superseded_by: Optional[str] = None


class Recommendation(BaseModel):
    """
    Complete TITAN Market Intelligence Recommendation.

    This is the final output from the CIO containing all analysis,
    verdict, targets, invalidation, and full audit trail.
    """

    # === IDENTITY ===
    id: str
    timestamp: str
    symbol: str
    asset_class: AssetClass
    instrument_name: Optional[str] = None

    # === THE VERDICT ===
    recommendaton: Verdict
    conviction_stars: int = Field(..., ge=1, le=5)
    composite_score: float
    confidence_pct: int = Field(..., ge=0, le=100)
    analyst_agreement: str
    agreement_distribution: str
    contested: bool = False

    # === EXPECTED MOVE ===
    expected_direction: str  # "UP" | "DOWN" | "SIDEWAYS"
    expected_magnitude: str  # "MINIMAL" | "MODERATE" | "SIGNIFICANT" | "EXTREME"
    key_targets: List[float] = []
    key_invalidation: float
    time_horizon: str
    current_price: float

    # === ANALYST BREAKDOWN ===
    analyst_verdicts: Dict[str, AnalystVerdictDetail] = {}

    # === WEIGHT AUDIT TRAIL ===
    weight_audit: Optional[WeightAudit] = None

    # === CONSENSUS MATH ===
    consensus_details: Optional[ConsensusDetails] = None

    # === SCENARIOS ===
    scenarios: Optional[Dict[str, Scenario]] = None

    # === NARRATIVE ===
    narrative: str = ""

    # === MARKET CONTEXT ===
    market_context: Optional["MarketContext"] = None
    timeframe_alignment: Optional[TimeframeAlignment] = None

    # === RELATED RECOMMENDATIONS ===
    related: List[Dict[str, Any]] = []

    # === AGENT SYSTEM HEALTH ===
    system_health: Optional[SystemHealth] = None

    # === LIFECYCLE ===
    lifecycle: Optional[RecommendationLifecycle] = None

    # === META ===
    meta: Optional[RecommendationMeta] = None

    @validator("composite_score")
    def score_range(cls, v):
        if not -3.0 <= v <= 3.0:
            raise ValueError("composite_score must be between -3.0 and 3.0")
        return v

    @validator("conviction_stars")
    def stars_valid(cls, v):
        if v not in [1, 2, 3, 4, 5]:
            raise ValueError("conviction_stars must be 1-5")
        return v


class MarketData(BaseModel):
    """
    Market data container for OHLCV candles across timeframes.

    Uses numpy arrays for performance.
    """

    symbol: str
    candles_by_tf: Dict[str, Any]  # {timeframe: np.ndarray}
    current_price: float
    timestamp_utc: str
    current_session: str
    is_market_open: bool = True


class Instrument(BaseModel):
    """
    Instrument/metadata and configuration.
    """

    symbol: str
    name: str
    asset_class: AssetClass
    pip_value: float
    digits: int
    point_size: float
    contract_size: Optional[float] = None
    session_schedule: Optional[Dict[str, Any]] = None
    swap_long: float = 0.0
    swap_short: float = 0.0
    is_active: bool = True
