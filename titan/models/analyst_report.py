"""
TITAN MARKET INTELLIGENCE - Analyst Report Models
Pydantic model for senior analyst reports.
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from .enums import Verdict, AgentStatus


class AnalystReport(BaseModel):
    """
    Report from a senior analyst to the CIO.

    Contains verdict, confidence, key findings, and sub-agent health.
    """

    # === IDENTITY ===
    analyst: str  # "MARKET_STRUCTURE" | "QUANTITATIVE" | ...
    analyst_id: str = ""  # "1" | "2" | ... | "10" (derived from analyst if not set)
    analyst_name: str = ""  # Human-readable name
    timestamp: str = ""
    symbol: str = ""

    # === THE VERDICT ===
    verdict: Verdict
    confidence: float = Field(..., ge=0.0, le=1.0)
    sub_agent_coverage: str  # "7/7" or "5/8" etc.

    # === KEY FINDINGS ===
    key_findings: List[str] = []
    key_zones: Optional[Dict[str, Any]] = None
    narrative: Optional[str] = None

    # === SUB-AGENT HEALTH ===
    sub_agent_health: Dict[str, str] = {}  # {agent_id: "OK" | "FAILED" | "DEGRADED"}

    # === TIMEFRAME BIAS ===
    timeframe_bias: Optional[Dict[str, str]] = None

    # === ADDITIONAL CONTEXT ===
    additional_data: Dict[str, Any] = {}

    # === METADATA ===
    processing_time_ms: int = 0
    total_sub_agents_invoked: int = 0


class AnalystInput(BaseModel):
    """Input for senior analyst analysis."""
    symbol: str
    market_data: "MarketData"
    context: "MarketContext"
    sub_agent_config: Optional[Dict[str, Any]] = None
