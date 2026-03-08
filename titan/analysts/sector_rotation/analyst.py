"""
TITAN MARKET INTELLIGENCE - Sector Rotation Analyst (Senior Analyst #6)
Sector performance analysis and rotation signals.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SeniorAnalystBase
from core.constants import BASE_WEIGHTS
from models import AnalystReport, Verdict
from .sub_agents.sector_performance import SectorPerformanceTracker
from .sub_agents.rotation_detector import RotationDetector
from .sub_agents.relative_strength import RelativeStrengthAnalyzer
from .sub_agents.leaders_laggards import LeadersLaggardsAnalyzer
from .sub_agents.style_rotation import StyleRotationAnalyzer


class SectorRotationAnalyst(SeniorAnalystBase):
    """
    Senior Analyst #6: Sector Rotation
    Philosophy: "Follow the money flow between sectors"

    Manages 5 sub-agents:
        1. Sector Performance Tracker - Sector returns analysis
        2. Rotation Detector - Sector rotation signals
        3. Relative Strength Analyzer - RS vs market
        4. Leaders/Laggards Analyzer - Top/bottom performers
        5. Style Rotation Analyzer - Growth vs Value, etc.

    Weight: 10% of total consensus
    """

    @property
    def analyst_id(self) -> str:
        return "6"

    @property
    def analyst_name(self) -> str:
        return "SECTOR_ROTATION"

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__()
        self.config = config or {}

        self.sector_perf = SectorPerformanceTracker(self.config.get("sector_perf", {}))
        self.rotation_detector = RotationDetector(self.config.get("rotation", {}))
        self.relative_strength = RelativeStrengthAnalyzer(self.config.get("rs", {}))
        self.leaders_laggards = LeadersLaggardsAnalyzer(self.config.get("leaders", {}))
        self.style_rotation = StyleRotationAnalyzer(self.config.get("style", {}))

    def _get_sub_agents(self):
        return [
            self.sector_perf,
            self.rotation_detector,
            self.relative_strength,
            self.leaders_laggards,
            self.style_rotation,
        ]

    def _synthesize(self, sub_outputs: Dict[str, Any]) -> AnalystReport:
        """Synthesize sector rotation analysis."""
        sector_output = sub_outputs.get("sector_performance_tracker")
        rotation_output = sub_outputs.get("rotation_detector")
        rs_output = sub_outputs.get("relative_strength_analyzer")
        leaders_output = sub_outputs.get("leaders_laggards_analyzer")
        style_output = sub_outputs.get("style_rotation_analyzer")

        bullish_score = 0
        bearish_score = 0
        key_findings = []

        # Sector performance
        if sector_output:
            leading_sectors = self._get(sector_output, "leading_sectors", [])
            lagging_sectors = self._get(sector_output, "lagging_sectors", [])

            # Risk-on sectors leading = bullish
            risk_on = ["Technology", "Consumer Discretionary", "Financials"]
            risk_off = ["Utilities", "Consumer Staples", "Healthcare"]

            if any(s in leading_sectors for s in risk_on):
                bullish_score += 1
                key_findings.append("Risk-on sectors leading")

            if any(s in leading_sectors for s in risk_off):
                bearish_score += 1
                key_findings.append("Defensive sectors leading")

        # Rotation signals
        if rotation_output:
            rotation_direction = self._get(rotation_output, "direction", "NEUTRAL")
            rotation_strength = self._get(rotation_output, "strength", 0)

            if rotation_direction == "RISK_ON":
                bullish_score += 1.5 * rotation_strength
                key_findings.append(f"Rotation to risk-on (strength: {rotation_strength:.1f})")
            elif rotation_direction == "RISK_OFF":
                bearish_score += 1.5 * rotation_strength
                key_findings.append(f"Rotation to risk-off (strength: {rotation_strength:.1f})")

        # Style rotation
        if style_output:
            growth_vs_value = self._get(style_output, "growth_vs_value", "NEUTRAL")
            if growth_vs_value == "GROWTH_LEADING":
                bullish_score += 0.5
                key_findings.append("Growth outperforming Value")
            elif growth_vs_value == "VALUE_LEADING":
                bearish_score += 0.5
                key_findings.append("Value outperforming Growth")

        # Determine verdict
        score_diff = bullish_score - bearish_score

        if score_diff > 2:
            verdict = Verdict.BULLISH
            confidence = 0.70
        elif score_diff < -2:
            verdict = Verdict.BEARISH
            confidence = 0.70
        elif score_diff > 0.5:
            verdict = Verdict.LEAN_BULLISH
            confidence = 0.60
        elif score_diff < -0.5:
            verdict = Verdict.LEAN_BEARISH
            confidence = 0.60
        else:
            verdict = Verdict.NEUTRAL
            confidence = 0.50

        return AnalystReport(
            analyst=self.analyst_id,
            analyst_name=self.analyst_name,
            timestamp="",
            symbol="",
            verdict=verdict,
            confidence=confidence,
            sub_agent_coverage="5/5",
            key_findings=key_findings,
            sub_agent_health={
                "sector_performance_tracker": "OK" if sector_output else "SKIPPED",
                "rotation_detector": "OK" if rotation_output else "SKIPPED",
                "relative_strength_analyzer": "OK" if rs_output else "SKIPPED",
                "leaders_laggards_analyzer": "OK" if leaders_output else "SKIPPED",
                "style_rotation_analyzer": "OK" if style_output else "SKIPPED",
            },
            timeframe_bias={},
            additional_data={
                "bullish_score": bullish_score,
                "bearish_score": bearish_score,
            },
        )
