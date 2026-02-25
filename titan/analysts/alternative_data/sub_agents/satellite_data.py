"""
Satellite Data Analyzer (Sub-Agent 9.1)
"""

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class SatelliteInput(BaseModel):
    symbol: str


class SatelliteOutput(BaseModel):
    retail_traffic_change: float
    oil_storage_change: float
    confidence: float = 0.5


class SatelliteDataAnalyzer(SubAgentBase[SatelliteInput, SatelliteOutput]):
    """Analyzes satellite imagery data."""

    @property
    def agent_id(self) -> str:
        return "9.1_satellite_data_analyzer"

    def _analyze(self, input_data: SatelliteInput) -> SatelliteOutput:
        return SatelliteOutput(
            retail_traffic_change=2.5,
            oil_storage_change=-1.2,
            confidence=0.6,
        )
