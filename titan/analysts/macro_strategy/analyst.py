"""
TITAN MARKET INTELLIGENCE - Macro Strategy Analyst (Senior Analyst #3)
Macro-economic analysis, central bank policy, and economic indicators.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SeniorAnalystBase
from core.constants import BASE_WEIGHTS
from models import (
    AnalystReport,
    Verdict,
    AnalystInput,
)
from .sub_agents.central_bank_tracker import CentralBankTracker
from .sub_agents.economic_calendar_analyzer import EconomicCalendarAnalyzer
from .sub_agents.interest_rate_analyzer import InterestRateAnalyzer
from .sub_agents.inflation_monitor import InflationMonitor
from .sub_agents.gdp_tracker import GDPTracker
from .sub_agents.employment_analyzer import EmploymentAnalyzer


class MacroStrategyAnalyst(SeniorAnalystBase):
    """
    Senior Analyst #3: Macro Strategy
    Philosophy: "Trade the policy, not the price"

    Manages 6 sub-agents:
        1. Central Bank Tracker - Fed, ECB, BOJ, BOE policy stance
        2. Economic Calendar Analyzer - Upcoming events risk assessment
        3. Interest Rate Analyzer - Rate differentials and expectations
        4. Inflation Monitor - CPI, PPI, PCE trends
        5. GDP Tracker - Growth momentum and forecasts
        6. Employment Analyzer - NFP, unemployment trends

    Weight: 13% of total consensus
    """

    @property
    def analyst_id(self) -> str:
        return "3"

    @property
    def analyst_name(self) -> str:
        return "MACRO_STRATEGY"

    def __init__(self, config: Dict[str, Any] = None):
        """Initialize Macro Strategy analyst with all sub-agents."""
        super().__init__()

        self.config = config or {}

        # Initialize all 6 sub-agents
        self.central_bank_tracker = CentralBankTracker(self.config.get("central_bank", {}))
        self.economic_calendar = EconomicCalendarAnalyzer(self.config.get("calendar", {}))
        self.interest_rate_analyzer = InterestRateAnalyzer(self.config.get("rates", {}))
        self.inflation_monitor = InflationMonitor(self.config.get("inflation", {}))
        self.gdp_tracker = GDPTracker(self.config.get("gdp", {}))
        self.employment_analyzer = EmploymentAnalyzer(self.config.get("employment", {}))

    def _get_sub_agents(self):
        """Return list of all sub-agent instances."""
        return [
            self.central_bank_tracker,
            self.economic_calendar,
            self.interest_rate_analyzer,
            self.inflation_monitor,
            self.gdp_tracker,
            self.employment_analyzer,
        ]

    def _synthesize(self, sub_outputs: Dict[str, Any]) -> AnalystReport:
        """
        Synthesize sub-agent outputs into unified macro verdict.

        Macro scoring:
            - Central bank divergence = strong currency direction
            - Rate differential widening = favor higher rate currency
            - Economic surprise index direction
            - Inflation trajectory impact on policy
        """
        cb_output = sub_outputs.get("central_bank_tracker")
        calendar_output = sub_outputs.get("economic_calendar")
        rates_output = sub_outputs.get("interest_rate_analyzer")
        inflation_output = sub_outputs.get("inflation_monitor")
        gdp_output = sub_outputs.get("gdp_tracker")
        employment_output = sub_outputs.get("employment_analyzer")

        bullish_score = 0
        bearish_score = 0
        key_findings = []
        confluence_count = 0

        # Central Bank stance
        if cb_output:
            stance = self._get(cb_output, "overall_stance", "NEUTRAL")
            divergence = self._get(cb_output, "policy_divergence", 0)

            if stance == "HAWKISH":
                bullish_score += 2
                confluence_count += 1
                key_findings.append(f"Central banks hawkish (divergence: {divergence:.1f})")
            elif stance == "DOVISH":
                bearish_score += 2
                confluence_count += 1
                key_findings.append(f"Central banks dovish (divergence: {divergence:.1f})")

            if self._get(cb_output, "upcoming_decision_risk"):
                key_findings.append(f"Upcoming rate decision in {self._get(cb_output, 'days_to_decision', '?')} days")

        # Interest rate differential
        if rates_output:
            differential = self._get(rates_output, "rate_differential", 0)
            trend = self._get(rates_output, "differential_trend", "STABLE")

            if differential > 0.5 and trend == "WIDENING":
                bullish_score += 1.5
                confluence_count += 1
                key_findings.append(f"Rate differential widening (+{differential:.2f}%)")
            elif differential < -0.5 and trend == "WIDENING":
                bearish_score += 1.5
                confluence_count += 1
                key_findings.append(f"Rate differential narrowing ({differential:.2f}%)")

        # Inflation
        if inflation_output:
            inflation_trend = self._get(inflation_output, "trend", "STABLE")
            surprise = self._get(inflation_output, "surprise_index", 0)

            if inflation_trend == "RISING":
                # Rising inflation = potential rate hikes = bullish for currency
                bullish_score += 1
                key_findings.append(f"Inflation rising (surprise: {surprise:+.2f})")
            elif inflation_trend == "FALLING":
                bearish_score += 1
                key_findings.append(f"Inflation falling (surprise: {surprise:+.2f})")

        # GDP growth
        if gdp_output:
            growth_momentum = self._get(gdp_output, "momentum", "NEUTRAL")
            surprise = self._get(gdp_output, "surprise_index", 0)

            if growth_momentum == "ACCELERATING":
                bullish_score += 1
                confluence_count += 0.5
                key_findings.append(f"GDP accelerating (surprise: {surprise:+.2f})")
            elif growth_momentum == "DECELERATING":
                bearish_score += 1
                confluence_count += 0.5
                key_findings.append(f"GDP decelerating (surprise: {surprise:+.2f})")

        # Employment
        if employment_output:
            labor_strength = self._get(employment_output, "labor_strength", "NEUTRAL")
            nfp_trend = self._get(employment_output, "nfp_trend", "STABLE")

            if labor_strength == "STRONG":
                bullish_score += 0.5
                key_findings.append(f"Labor market strong (NFP: {nfp_trend})")
            elif labor_strength == "WEAK":
                bearish_score += 0.5
                key_findings.append(f"Labor market weak (NFP: {nfp_trend})")

        # Event risk from calendar
        if calendar_output:
            event_risk = self._get(calendar_output, "event_risk_level", "LOW")
            high_impact_events = self._get(calendar_output, "high_impact_count", 0)

            if event_risk == "HIGH":
                key_findings.append(f"HIGH event risk: {high_impact_events} high-impact events")

        # Determine verdict
        score_diff = bullish_score - bearish_score

        if score_diff > 2.5:
            verdict = Verdict.STRONG_BULLISH
            confidence = 0.85
        elif score_diff > 1.0:
            verdict = Verdict.BULLISH
            confidence = 0.75
        elif score_diff < -2.5:
            verdict = Verdict.STRONG_BEARISH
            confidence = 0.85
        elif score_diff < -1.0:
            verdict = Verdict.BEARISH
            confidence = 0.75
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
            sub_agent_coverage="6/6",
            key_findings=key_findings,
            sub_agent_health={
                "central_bank_tracker": "OK" if cb_output else "SKIPPED",
                "economic_calendar": "OK" if calendar_output else "SKIPPED",
                "interest_rate_analyzer": "OK" if rates_output else "SKIPPED",
                "inflation_monitor": "OK" if inflation_output else "SKIPPED",
                "gdp_tracker": "OK" if gdp_output else "SKIPPED",
                "employment_analyzer": "OK" if employment_output else "SKIPPED",
            },
            timeframe_bias={
                "D1": self._get_tf_bias(bullish_score, bearish_score),
                "W1": self._get_tf_bias(bullish_score, bearish_score),
            },
            additional_data={
                "confluence_count": confluence_count,
                "bullish_score": bullish_score,
                "bearish_score": bearish_score,
                "macro_regime": self._get(cb_output, "overall_stance", "NEUTRAL") if cb_output else "NEUTRAL",
            },
        )

    def _get_tf_bias(self, bullish: float, bearish: float) -> str:
        """Determine timeframe bias from scores."""
        if bullish > bearish + 1:
            return "BULLISH"
        elif bearish > bullish + 1:
            return "BEARISH"
        return "NEUTRAL"
