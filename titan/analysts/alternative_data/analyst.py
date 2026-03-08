"""
TITAN MARKET INTELLIGENCE - Alternative Data Analyst (Senior Analyst #9)
Unconventional data sources for trading signals.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SeniorAnalystBase
from core.constants import BASE_WEIGHTS
from models import AnalystReport, Verdict
from .sub_agents.satellite_data import SatelliteDataAnalyzer
from .sub_agents.credit_card_data import CreditCardDataAnalyzer
from .sub_agents.web_traffic import WebTrafficAnalyzer
from .sub_agents.app_analytics import AppAnalyticsAnalyzer
from .sub_agents.supply_chain import SupplyChainAnalyzer


class AlternativeDataAnalyst(SeniorAnalystBase):
    """
    Senior Analyst #9: Alternative Data
    Philosophy: "Information edge from unconventional sources"

    Manages 5 sub-agents:
        1. Satellite Data Analyzer - Parking lots, oil tanks, etc.
        2. Credit Card Data Analyzer - Consumer spending
        3. Web Traffic Analyzer - Website traffic trends
        4. App Analytics Analyzer - App usage trends
        5. Supply Chain Analyzer - Supply chain disruptions

    Weight: 5% of total consensus
    """

    @property
    def analyst_id(self) -> str:
        return "9"

    @property
    def analyst_name(self) -> str:
        return "ALTERNATIVE_DATA"

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__()
        self.config = config or {}

        self.satellite = SatelliteDataAnalyzer(self.config.get("satellite", {}))
        self.credit_card = CreditCardDataAnalyzer(self.config.get("credit_card", {}))
        self.web_traffic = WebTrafficAnalyzer(self.config.get("web", {}))
        self.app_analytics = AppAnalyticsAnalyzer(self.config.get("app", {}))
        self.supply_chain = SupplyChainAnalyzer(self.config.get("supply", {}))

    def _get_sub_agents(self):
        return [self.satellite, self.credit_card, self.web_traffic, self.app_analytics, self.supply_chain]

    def _synthesize(self, sub_outputs: Dict[str, Any]) -> AnalystReport:
        """Synthesize alternative data analysis."""
        sat_output = sub_outputs.get("satellite_data_analyzer")
        cc_output = sub_outputs.get("credit_card_data_analyzer")
        web_output = sub_outputs.get("web_traffic_analyzer")
        app_output = sub_outputs.get("app_analytics_analyzer")
        supply_output = sub_outputs.get("supply_chain_analyzer")

        bullish_score = 0
        bearish_score = 0
        key_findings = []

        # Credit card data
        if cc_output:
            spending_change = self._get(cc_output, "spending_change_yoy", 0)
            if spending_change > 5:
                bullish_score += 1
                key_findings.append(f"Consumer spending up {spending_change:.1f}% YoY")
            elif spending_change < -5:
                bearish_score += 1
                key_findings.append(f"Consumer spending down {abs(spending_change):.1f}% YoY")

        # Web traffic
        if web_output:
            traffic_trend = self._get(web_output, "traffic_trend", "STABLE")
            if traffic_trend == "GROWING":
                bullish_score += 0.5
                key_findings.append("Web traffic growing")
            elif traffic_trend == "DECLINING":
                bearish_score += 0.5
                key_findings.append("Web traffic declining")

        # App analytics
        if app_output:
            dau_trend = self._get(app_output, "dau_trend", "STABLE")
            if dau_trend == "GROWING":
                bullish_score += 0.5

        # Supply chain
        if supply_output:
            disruption_level = self._get(supply_output, "disruption_level", "LOW")
            if disruption_level == "HIGH":
                bearish_score += 1
                key_findings.append("Supply chain disruptions elevated")

        # Determine verdict
        score_diff = bullish_score - bearish_score

        if score_diff > 1.5:
            verdict = Verdict.BULLISH
            confidence = 0.65
        elif score_diff < -1.5:
            verdict = Verdict.BEARISH
            confidence = 0.65
        elif score_diff > 0.5:
            verdict = Verdict.LEAN_BULLISH
            confidence = 0.55
        elif score_diff < -0.5:
            verdict = Verdict.LEAN_BEARISH
            confidence = 0.55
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
                "satellite_data_analyzer": "OK" if sat_output else "SKIPPED",
                "credit_card_data_analyzer": "OK" if cc_output else "SKIPPED",
                "web_traffic_analyzer": "OK" if web_output else "SKIPPED",
                "app_analytics_analyzer": "OK" if app_output else "SKIPPED",
                "supply_chain_analyzer": "OK" if supply_output else "SKIPPED",
            },
            timeframe_bias={},
            additional_data={"bullish_score": bullish_score, "bearish_score": bearish_score},
        )
