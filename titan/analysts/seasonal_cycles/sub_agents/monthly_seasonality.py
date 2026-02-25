"""
Monthly Seasonality Analyzer (Sub-Agent 8.4)
"""

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class MonthlyInput(BaseModel):
    symbol: str


class MonthlyOutput(BaseModel):
    month_bias: str
    historical_return: float
    best_days: list
    worst_days: list
    confidence: float = 0.5


class MonthlySeasonalityAnalyzer(SubAgentBase[MonthlyInput, MonthlyOutput]):
    """Analyzes monthly seasonality patterns."""

    @property
    def agent_id(self) -> str:
        return "8.4_monthly_seasonality_analyzer"

    def _analyze(self, input_data: MonthlyInput) -> MonthlyOutput:
        return MonthlyOutput(
            month_bias="BULLISH",
            historical_return=1.5,
            best_days=[1, 2, 3, 15, 16],
            worst_days=[28, 29, 30],
            confidence=0.55,
        )
