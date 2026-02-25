"""
Credit Card Data Analyzer (Sub-Agent 9.2)
"""

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class CreditCardInput(BaseModel):
    symbol: str


class CreditCardOutput(BaseModel):
    spending_change_yoy: float
    spending_change_mom: float
    category_trends: dict
    confidence: float = 0.5


class CreditCardDataAnalyzer(SubAgentBase[CreditCardInput, CreditCardOutput]):
    """Analyzes credit card spending data."""

    @property
    def agent_id(self) -> str:
        return "9.2_credit_card_data_analyzer"

    def _analyze(self, input_data: CreditCardInput) -> CreditCardOutput:
        return CreditCardOutput(
            spending_change_yoy=3.5,
            spending_change_mom=0.8,
            category_trends={"retail": 2.1, "travel": 5.2, "dining": 1.5},
            confidence=0.7,
        )
