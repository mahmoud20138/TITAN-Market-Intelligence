"""
Geopolitical Risk Monitor (Sub-Agent 7.1)
"""

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class GeoRiskInput(BaseModel):
    symbol: str


class GeoRiskOutput(BaseModel):
    risk_level: str
    risk_score: float
    active_conflicts: int
    confidence: float = 0.5


class GeopoliticalRiskMonitor(SubAgentBase[GeoRiskInput, GeoRiskOutput]):
    """Monitors global geopolitical risk."""

    @property
    def agent_id(self) -> str:
        return "7.1_geopolitical_risk_monitor"

    def _analyze(self, input_data: GeoRiskInput) -> GeoRiskOutput:
        return GeoRiskOutput(
            risk_level="MODERATE",
            risk_score=45.0,
            active_conflicts=3,
            confidence=0.6,
        )
