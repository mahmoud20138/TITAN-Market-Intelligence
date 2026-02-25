"""
Trade War Tracker (Sub-Agent 7.2)
"""

from core.agent_framework import SubAgentBase
from pydantic import BaseModel
from typing import List


class TradeWarInput(BaseModel):
    symbol: str


class TradeWarOutput(BaseModel):
    tension_level: str
    affected_assets: List[str]
    tariff_changes: int
    confidence: float = 0.5


class TradeWarTracker(SubAgentBase[TradeWarInput, TradeWarOutput]):
    """Tracks trade war developments."""

    @property
    def agent_id(self) -> str:
        return "7.2_trade_war_tracker"

    def _analyze(self, input_data: TradeWarInput) -> TradeWarOutput:
        return TradeWarOutput(
            tension_level="LOW",
            affected_assets=["USDCNH", "XAUUSD"],
            tariff_changes=0,
            confidence=0.6,
        )
