"""
TITAN MARKET INTELLIGENCE - Volatility Regime Analyst (Senior Analyst #5)
Volatility analysis, regime detection, and squeeze identification.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SeniorAnalystBase
from core.constants import BASE_WEIGHTS
from models import AnalystReport, Verdict
from models.enums import VolRegime
from .sub_agents.atr_analyzer import ATRAnalyzer
from .sub_agents.volatility_index import VolatilityIndexTracker
from .sub_agents.squeeze_detector import SqueezeDetector
from .sub_agents.vol_clustering import VolatilityClusteringAnalyzer
from .sub_agents.regime_detector import VolatilityRegimeDetector


class VolatilityRegimeAnalyst(SeniorAnalystBase):
    """
    Senior Analyst #5: Volatility Regime
    Philosophy: "Volatility precedes price movement"

    Manages 5 sub-agents:
        1. ATR Analyzer - Average True Range analysis
        2. Volatility Index Tracker - VIX and implied vol
        3. Squeeze Detector - Bollinger/Keltner squeeze
        4. Volatility Clustering - GARCH-like analysis
        5. Regime Detector - Volatility regime classification

    Weight: 8% of total consensus
    """

    @property
    def analyst_id(self) -> str:
        return "5"

    @property
    def analyst_name(self) -> str:
        return "VOLATILITY_REGIME"

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__()
        self.config = config or {}

        # Initialize sub-agents
        self.atr_analyzer = ATRAnalyzer(self.config.get("atr", {}))
        self.vol_index = VolatilityIndexTracker(self.config.get("vol_index", {}))
        self.squeeze_detector = SqueezeDetector(self.config.get("squeeze", {}))
        self.vol_clustering = VolatilityClusteringAnalyzer(self.config.get("clustering", {}))
        self.regime_detector = VolatilityRegimeDetector(self.config.get("regime", {}))

    def _get_sub_agents(self):
        return [
            self.atr_analyzer,
            self.vol_index,
            self.squeeze_detector,
            self.vol_clustering,
            self.regime_detector,
        ]

    def _synthesize(self, sub_outputs: Dict[str, Any]) -> AnalystReport:
        """Synthesize volatility analysis into verdict."""
        atr_output = sub_outputs.get("atr_analyzer")
        vol_index_output = sub_outputs.get("volatility_index")
        squeeze_output = sub_outputs.get("squeeze_detector")
        clustering_output = sub_outputs.get("vol_clustering")
        regime_output = sub_outputs.get("regime_detector")

        bullish_score = 0
        bearish_score = 0
        key_findings = []

        # Get current regime
        current_regime = VolRegime.NORMAL
        if regime_output:
            current_regime = self._get(regime_output, "regime", VolRegime.NORMAL)
            key_findings.append(f"Volatility regime: {current_regime.value}")

        # ATR analysis
        if atr_output:
            atr_percentile = self._get(atr_output, "percentile", 50)
            atr_trend = self._get(atr_output, "trend", "STABLE")

            if atr_percentile < 20:
                key_findings.append(f"ATR extremely low ({atr_percentile:.0f}th percentile)")
                # Low vol often precedes breakout
            elif atr_percentile > 80:
                key_findings.append(f"ATR extremely high ({atr_percentile:.0f}th percentile)")

        # Squeeze detection
        if squeeze_output:
            squeeze_active = self._get(squeeze_output, "squeeze_active", False)
            squeeze_duration = self._get(squeeze_output, "bars_in_squeeze", 0)

            if squeeze_active:
                key_findings.append(f"Squeeze active ({squeeze_duration} bars)")
                # Squeeze doesn't indicate direction, just potential move
            elif self._get(squeeze_output, "recently_fired"):
                direction = self._get(squeeze_output, "fired_direction", "NEUTRAL")
                if direction == "BULLISH":
                    bullish_score += 2
                    key_findings.append("Squeeze fired bullish")
                elif direction == "BEARISH":
                    bearish_score += 2
                    key_findings.append("Squeeze fired bearish")

        # Volatility clustering
        if clustering_output:
            expected_vol_change = self._get(clustering_output, "expected_change", "STABLE")
            if expected_vol_change == "INCREASING":
                key_findings.append("Volatility expected to increase")

        # Volatility index
        if vol_index_output:
            vix_level = self._get(vol_index_output, "vix_level", 20)
            vix_term_structure = self._get(vol_index_output, "term_structure", "NORMAL")

            if vix_level > 30:
                key_findings.append(f"VIX elevated ({vix_level:.1f}) - fear high")
                # Often contrarian bullish at extreme fear
                if vix_level > 35:
                    bullish_score += 1
            elif vix_level < 12:
                key_findings.append(f"VIX low ({vix_level:.1f}) - complacency")

            if vix_term_structure == "INVERTED":
                key_findings.append("VIX term structure inverted (panic)")

        # Determine verdict based on regime
        if current_regime == VolRegime.COMPRESSION:
            verdict = Verdict.NEUTRAL
            confidence = 0.5
            key_findings.append("Compression mode - wait for breakout")
        elif current_regime == VolRegime.EXTREME:
            verdict = Verdict.NEUTRAL
            confidence = 0.4
            key_findings.append("Extreme volatility - high uncertainty")
        else:
            # Use squeeze and other signals
            score_diff = bullish_score - bearish_score
            if score_diff > 1:
                verdict = Verdict.BULLISH
                confidence = 0.65
            elif score_diff < -1:
                verdict = Verdict.BEARISH
                confidence = 0.65
            else:
                verdict = Verdict.NEUTRAL
                confidence = 0.5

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
                "atr_analyzer": "OK" if atr_output else "SKIPPED",
                "volatility_index": "OK" if vol_index_output else "SKIPPED",
                "squeeze_detector": "OK" if squeeze_output else "SKIPPED",
                "vol_clustering": "OK" if clustering_output else "SKIPPED",
                "regime_detector": "OK" if regime_output else "SKIPPED",
            },
            timeframe_bias={},
            additional_data={
                "regime": current_regime.value,
                "squeeze_active": self._get(squeeze_output, "squeeze_active", False) if squeeze_output else False,
            },
        )
