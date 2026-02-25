"""
TITAN MARKET INTELLIGENCE - Sector Performance Tracker (Sub-Agent 6.1)
"""

from core.agent_framework import SubAgentBase
from pydantic import BaseModel
from typing import List, Dict, Any


class SectorPerfInput(BaseModel):
    symbol: str


class SectorPerfOutput(BaseModel):
    leading_sectors: List[str]
    lagging_sectors: List[str]
    sector_momentum: Dict[str, float]
    breadth: float
    confidence: float = 0.5


class SectorPerformanceTracker(SubAgentBase[SectorPerfInput, SectorPerfOutput]):
    """Tracks sector performance and rankings."""

    @property
    def agent_id(self) -> str:
        return "6.1_sector_performance_tracker"

    def __init__(self, config: dict = None):
        super().__init__()
        self.sector_data = {
            "Technology": 2.5,
            "Healthcare": 1.2,
            "Financials": 0.8,
            "Consumer Discretionary": 1.5,
            "Consumer Staples": -0.3,
            "Energy": -1.2,
            "Utilities": -0.8,
            "Materials": 0.5,
            "Industrials": 1.0,
            "Real Estate": 0.2,
        }

    def _analyze(self, input_data: SectorPerfInput) -> SectorPerfOutput:
        sorted_sectors = sorted(self.sector_data.items(), key=lambda x: x[1], reverse=True)
        leading = [s[0] for s in sorted_sectors[:3]]
        lagging = [s[0] for s in sorted_sectors[-3:]]

        positive = sum(1 for v in self.sector_data.values() if v > 0)
        breadth = positive / len(self.sector_data)

        return SectorPerfOutput(
            leading_sectors=leading,
            lagging_sectors=lagging,
            sector_momentum=self.sector_data,
            breadth=breadth,
            confidence=0.7,
        )
