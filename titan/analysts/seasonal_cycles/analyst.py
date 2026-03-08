"""
TITAN MARKET INTELLIGENCE - Seasonal Cycles Analyst (Senior Analyst #8)
Seasonality patterns and cycle detection.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SeniorAnalystBase
from core.constants import BASE_WEIGHTS
from models import AnalystReport, Verdict
from .sub_agents.seasonality_analyzer import SeasonalityAnalyzer
from .sub_agents.cycle_detector import CycleDetector
from .sub_agents.calendar_patterns import CalendarPatternAnalyzer
from .sub_agents.monthly_seasonality import MonthlySeasonalityAnalyzer


class SeasonalCyclesAnalyst(SeniorAnalystBase):
    """
    Senior Analyst #8: Seasonal Cycles
    Philosophy: "History rhymes"

    Manages 4 sub-agents:
        1. Seasonality Analyzer - Historical seasonal patterns
        2. Cycle Detector - Market cycles detection
        3. Calendar Pattern Analyzer - Day of week, month effects
        4. Monthly Seasonality Analyzer - Monthly patterns

    Weight: 6% of total consensus
    """

    @property
    def analyst_id(self) -> str:
        return "8"

    @property
    def analyst_name(self) -> str:
        return "SEASONAL_CYCLES"

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__()
        self.config = config or {}

        self.seasonality = SeasonalityAnalyzer(self.config.get("seasonality", {}))
        self.cycle_detector = CycleDetector(self.config.get("cycle", {}))
        self.calendar = CalendarPatternAnalyzer(self.config.get("calendar", {}))
        self.monthly = MonthlySeasonalityAnalyzer(self.config.get("monthly", {}))

    def _get_sub_agents(self):
        return [self.seasonality, self.cycle_detector, self.calendar, self.monthly]

    def _synthesize(self, sub_outputs: Dict[str, Any]) -> AnalystReport:
        """Synthesize seasonal analysis."""
        season_output = sub_outputs.get("seasonality_analyzer")
        cycle_output = sub_outputs.get("cycle_detector")
        calendar_output = sub_outputs.get("calendar_pattern_analyzer")
        monthly_output = sub_outputs.get("monthly_seasonality_analyzer")

        bullish_score = 0
        bearish_score = 0
        key_findings = []

        # Seasonality
        if season_output:
            seasonal_bias = self._get(season_output, "seasonal_bias", "NEUTRAL")
            historical_win_rate = self._get(season_output, "historical_win_rate", 0.5)

            if seasonal_bias == "BULLISH":
                bullish_score += historical_win_rate
                key_findings.append(f"Seasonal bullish bias ({historical_win_rate:.0%} historical)")
            elif seasonal_bias == "BEARISH":
                bearish_score += historical_win_rate
                key_findings.append(f"Seasonal bearish bias ({historical_win_rate:.0%} historical)")

        # Cycles
        if cycle_output:
            cycle_phase = self._get(cycle_output, "current_phase", "NEUTRAL")
            days_to_turn = self._get(cycle_output, "days_to_turn", 0)

            if cycle_phase == "BOTTOM":
                bullish_score += 1
                key_findings.append(f"Cycle bottom, potential turn in {days_to_turn} days")
            elif cycle_phase == "TOP":
                bearish_score += 1
                key_findings.append(f"Cycle top, potential turn in {days_to_turn} days")

        # Calendar patterns
        if calendar_output:
            day_effect = self._get(calendar_output, "day_of_week_effect", "NEUTRAL")
            month_effect = self._get(calendar_output, "month_effect", "NEUTRAL")

            if day_effect == "BULLISH":
                bullish_score += 0.3
            elif day_effect == "BEARISH":
                bearish_score += 0.3

            if month_effect == "BULLISH":
                bullish_score += 0.5
                key_findings.append("Bullish calendar month")
            elif month_effect == "BEARISH":
                bearish_score += 0.5
                key_findings.append("Bearish calendar month")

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
            sub_agent_coverage="4/4",
            key_findings=key_findings,
            sub_agent_health={
                "seasonality_analyzer": "OK" if season_output else "SKIPPED",
                "cycle_detector": "OK" if cycle_output else "SKIPPED",
                "calendar_pattern_analyzer": "OK" if calendar_output else "SKIPPED",
                "monthly_seasonality_analyzer": "OK" if monthly_output else "SKIPPED",
            },
            timeframe_bias={},
            additional_data={"bullish_score": bullish_score, "bearish_score": bearish_score},
        )
