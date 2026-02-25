"""
TITAN MARKET INTELLIGENCE - Market Context Models
Market state and context information.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from .enums import Regime, RiskRegime, VolRegime


class UpcomingEvent(BaseModel):
    """Upcoming economic or geopolitical event."""
    event: str
    time: str
    impact: str  # "LOW" | "MEDIUM" | "HIGH"
    hours_away: float
    consensus: Optional[str] = None
    previous: Optional[str] = None
    potential_impact: Optional[str] = None


class MarketContext(BaseModel):
    """
    Overall market context and state.

    Provides regime information, session, and upcoming events.
    """

    # === REGIME ===
    regime: Regime = Regime.MEAN_REVERTING
    volatility_regime: VolRegime = VolRegime.NORMAL
    risk_regime: RiskRegime = RiskRegime.TRANSITIONAL
    market_tradability: str = "NORMAL"

    # === TIME & SESSION ===
    current_session: str = "OFF_SESSION"  # "ASIAN" | "LONDON" | "NY" | "OVERLAP" | "OFF_SESSION"
    day_of_week: str = "MONDAY"
    timestamp_utc: str = ""

    # === TECHNICAL ===
    hurst_exponent: float = 0.5  # Random walk baseline
    alignment_score: float = 50  # Multi-timeframe alignment

    # === EVENTS ===
    upcoming_events: List[UpcomingEvent] = []
    high_impact_event_hours_away: Optional[float] = None

    # === INSTRUMENT ===
    symbol: str = ""
    asset_class: str = "FOREX"
    pip_value: float = 0.0001

    # === ADDITIONAL ===
    additional_data: Dict[str, Any] = {}
