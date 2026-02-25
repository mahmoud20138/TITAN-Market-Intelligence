"""
Supply Chain Analyzer (Sub-Agent 9.5)
"""

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class SupplyInput(BaseModel):
    symbol: str


class SupplyOutput(BaseModel):
    disruption_level: str
    shipping_cost_change: float
    inventory_levels: str
    confidence: float = 0.5


class SupplyChainAnalyzer(SubAgentBase[SupplyInput, SupplyOutput]):
    """Analyzes supply chain data."""

    @property
    def agent_id(self) -> str:
        return "9.5_supply_chain_analyzer"

    def _analyze(self, input_data: SupplyInput) -> SupplyOutput:
        return SupplyOutput(
            disruption_level="LOW",
            shipping_cost_change=-2.5,
            inventory_levels="NORMAL",
            confidence=0.6,
        )
