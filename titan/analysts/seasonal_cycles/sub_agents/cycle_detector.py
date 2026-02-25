"""
Cycle Detector (Sub-Agent 8.2)
"""

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class CycleInput(BaseModel):
    symbol: str


class CycleOutput(BaseModel):
    current_phase: str  # "BOTTOM" | "RISING" | "TOP" | "FALLING" | "NEUTRAL"
    days_to_turn: int
    cycle_length: int
    confidence: float = 0.5


class CycleDetector(SubAgentBase[CycleInput, CycleOutput]):
    """Detects market cycles."""

    @property
    def agent_id(self) -> str:
        return "8.2_cycle_detector"

    def _analyze(self, input_data: CycleInput) -> CycleOutput:
        return CycleOutput(
            current_phase="RISING",
            days_to_turn=45,
            cycle_length=90,
            confidence=0.55,
        )
