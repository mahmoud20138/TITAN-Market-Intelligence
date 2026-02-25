"""
Bond-Equity Analyzer (Sub-Agent 10.5)
"""

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class BondEquityInput(BaseModel):
    symbol: str


class BondEquityOutput(BaseModel):
    signal: str  # "RISK_ON" | "RISK_OFF" | "NEUTRAL"
    yields_trend: str
    spread_change: float
    confidence: float = 0.5


class BondEquityAnalyzer(SubAgentBase[BondEquityInput, BondEquityOutput]):
    """Analyzes bond-equity relationship."""

    @property
    def agent_id(self) -> str:
        return "10.5_bond_equity_analyzer"

    def _analyze(self, input_data: BondEquityInput) -> BondEquityOutput:
        return BondEquityOutput(
            signal="RISK_ON",
            yields_trend="RISING",
            spread_change=-0.05,
            confidence=0.6,
        )
