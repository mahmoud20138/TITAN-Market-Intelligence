"""
TITAN MARKET INTELLIGENCE - Geopolitical Analyst (Senior Analyst #7)
Geopolitical risk and event analysis.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SeniorAnalystBase
from core.constants import BASE_WEIGHTS
from models import AnalystReport, Verdict
from .sub_agents.geopolitical_risk import GeopoliticalRiskMonitor
from .sub_agents.trade_war_tracker import TradeWarTracker
from .sub_agents.sanctions_monitor import SanctionsMonitor
from .sub_agents.election_calendar import ElectionCalendarAnalyzer


class GeopoliticalAnalyst(SeniorAnalystBase):
    """
    Senior Analyst #7: Geopolitical
    Philosophy: "Politics moves markets"

    Manages 4 sub-agents:
        1. Geopolitical Risk Monitor - Overall risk assessment
        2. Trade War Tracker - Trade tensions and tariffs
        3. Sanctions Monitor - Sanctions and their impact
        4. Election Calendar - Political events calendar

    Weight: 5% of total consensus
    """

    @property
    def analyst_id(self) -> str:
        return "7"

    @property
    def analyst_name(self) -> str:
        return "GEOPOLITICAL"

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__()
        self.config = config or {}

        self.geo_risk = GeopoliticalRiskMonitor(self.config.get("geo_risk", {}))
        self.trade_war = TradeWarTracker(self.config.get("trade_war", {}))
        self.sanctions = SanctionsMonitor(self.config.get("sanctions", {}))
        self.elections = ElectionCalendarAnalyzer(self.config.get("elections", {}))

    def _get_sub_agents(self):
        return [self.geo_risk, self.trade_war, self.sanctions, self.elections]

    def _synthesize(self, sub_outputs: Dict[str, Any]) -> AnalystReport:
        """Synthesize geopolitical analysis."""
        geo_output = sub_outputs.get("geopolitical_risk_monitor")
        trade_output = sub_outputs.get("trade_war_tracker")
        sanctions_output = sub_outputs.get("sanctions_monitor")
        elections_output = sub_outputs.get("election_calendar_analyzer")

        bullish_score = 0
        bearish_score = 0
        key_findings = []

        # Geopolitical risk
        if geo_output:
            risk_level = self._get(geo_output, "risk_level", "LOW")
            risk_score = self._get(geo_output, "risk_score", 0)

            if risk_level == "HIGH" or risk_level == "CRITICAL":
                bearish_score += 2
                key_findings.append(f"Geopolitical risk elevated ({risk_level})")
            elif risk_level == "LOW":
                bullish_score += 0.5
                key_findings.append("Geopolitical risk low")

        # Trade wars
        if trade_output:
            tension_level = self._get(trade_output, "tension_level", "LOW")
            affected_assets = self._get(trade_output, "affected_assets", [])

            if tension_level == "HIGH":
                bearish_score += 1.5
                key_findings.append(f"Trade tensions elevated")
                if affected_assets:
                    key_findings.append(f"Affected: {', '.join(affected_assets[:3])}")

        # Sanctions
        if sanctions_output:
            new_sanctions = self._get(sanctions_output, "new_sanctions_this_week", 0)
            if new_sanctions > 0:
                bearish_score += 0.5 * new_sanctions
                key_findings.append(f"{new_sanctions} new sanctions this week")

        # Elections
        if elections_output:
            upcoming = self._get(elections_output, "days_to_major_election", 365)
            if upcoming < 30:
                key_findings.append(f"Major election in {upcoming} days")
                bearish_score += 0.5

        # Determine verdict
        score_diff = bullish_score - bearish_score

        if score_diff > 1:
            verdict = Verdict.LEAN_BULLISH
            confidence = 0.60
        elif score_diff < -2:
            verdict = Verdict.BEARISH
            confidence = 0.70
        elif score_diff < -1:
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
            sub_agent_coverage="4/4",
            key_findings=key_findings,
            sub_agent_health={
                "geopolitical_risk_monitor": "OK" if geo_output else "SKIPPED",
                "trade_war_tracker": "OK" if trade_output else "SKIPPED",
                "sanctions_monitor": "OK" if sanctions_output else "SKIPPED",
                "election_calendar_analyzer": "OK" if elections_output else "SKIPPED",
            },
            timeframe_bias={},
            additional_data={"bullish_score": bullish_score, "bearish_score": bearish_score},
        )
