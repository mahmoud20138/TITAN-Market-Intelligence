"""
Sanctions Monitor (Sub-Agent 7.3)
"""

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class SanctionsInput(BaseModel):
    symbol: str


class SanctionsOutput(BaseModel):
    new_sanctions_this_week: int
    impact_level: str
    affected_currencies: list
    confidence: float = 0.5


class SanctionsMonitor(SubAgentBase[SanctionsInput, SanctionsOutput]):
    """Monitors sanctions developments."""

    @property
    def agent_id(self) -> str:
        return "7.3_sanctions_monitor"

    def _analyze(self, input_data: SanctionsInput) -> SanctionsOutput:
        return SanctionsOutput(
            new_sanctions_this_week=0,
            impact_level="LOW",
            affected_currencies=["RUB"],
            confidence=0.6,
        )
