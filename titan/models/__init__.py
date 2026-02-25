"""
TITAN MARKET INTELLIGENCE - Data Models
All Pydantic models for type-safe data structures.
"""

from .enums import (
    Verdict,
    AssetClass,
    Timeframe,
    ScanType,
    RecStatus,
    AgentStatus,
    Priority,
    Regime,
    VolRegime,
    RiskRegime,
)

from .recommendation import Recommendation
from .analyst_report import AnalystReport, AnalystInput
from .sub_agent_output import (
    SubAgentInput,
    OrderBlock,
    FVG,
    LiquidityLevel,
    SwingPoint,
    WyckoffPhase,
    VolumeProfileOutput,
)
from .market_context import MarketContext
from .event_message import EventMessage
from .market_data import MarketData, Instrument, TickData, OrderBook, OHLCV

# Rebuild models that use forward references now that all classes are defined
SubAgentInput.model_rebuild()
Recommendation.model_rebuild()
AnalystInput.model_rebuild()

__all__ = [
    # Enums
    "Verdict",
    "AssetClass",
    "Timeframe",
    "ScanType",
    "RecStatus",
    "AgentStatus",
    "Priority",
    "Regime",
    "VolRegime",
    "RiskRegime",
    # Models
    "Recommendation",
    "AnalystReport",
    "AnalystInput",
    "SubAgentInput",
    "OrderBlock",
    "FVG",
    "LiquidityLevel",
    "SwingPoint",
    "WyckoffPhase",
    "VolumeProfileOutput",
    "MarketContext",
    "EventMessage",
    "MarketData",
    "Instrument",
    "TickData",
    "OrderBook",
    "OHLCV",
]
