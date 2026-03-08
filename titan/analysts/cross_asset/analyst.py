"""
TITAN MARKET INTELLIGENCE - Cross Asset Analyst (Senior Analyst #10)
Intermarket analysis and correlations.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SeniorAnalystBase
from core.constants import BASE_WEIGHTS
from models import AnalystReport, Verdict
from .sub_agents.correlation_matrix import CorrelationMatrixAnalyzer
from .sub_agents.divergence_detector import DivergenceDetector
from .sub_agents.lead_lag import LeadLagAnalyzer
from .sub_agents.currency_strength import CurrencyStrengthAnalyzer
from .sub_agents.bond_equity import BondEquityAnalyzer
from .sub_agents.commodity_fx import CommodityFXAnalyzer


class CrossAssetAnalyst(SeniorAnalystBase):
    """
    Senior Analyst #10: Cross Asset
    Philosophy: "Everything is connected"

    Manages 6 sub-agents:
        1. Correlation Matrix Analyzer - Asset correlations
        2. Divergence Detector - Intermarket divergences
        3. Lead-Lag Analyzer - Lead/lag relationships
        4. Currency Strength Analyzer - Currency strength indices
        5. Bond-Equity Analyzer - Bond-equity relationship
        6. Commodity-FX Analyzer - Commodity currency analysis

    Weight: 10% of total consensus
    """

    @property
    def analyst_id(self) -> str:
        return "10"

    @property
    def analyst_name(self) -> str:
        return "CROSS_ASSET"

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__()
        self.config = config or {}

        self.correlation = CorrelationMatrixAnalyzer(self.config.get("correlation", {}))
        self.divergence = DivergenceDetector(self.config.get("divergence", {}))
        self.lead_lag = LeadLagAnalyzer(self.config.get("lead_lag", {}))
        self.currency_strength = CurrencyStrengthAnalyzer(self.config.get("currency", {}))
        self.bond_equity = BondEquityAnalyzer(self.config.get("bond_equity", {}))
        self.commodity_fx = CommodityFXAnalyzer(self.config.get("commodity", {}))

    def _get_sub_agents(self):
        return [
            self.correlation,
            self.divergence,
            self.lead_lag,
            self.currency_strength,
            self.bond_equity,
            self.commodity_fx,
        ]

    def _synthesize(self, sub_outputs: Dict[str, Any]) -> AnalystReport:
        """Synthesize cross-asset analysis."""
        corr_output = sub_outputs.get("correlation_matrix_analyzer")
        div_output = sub_outputs.get("divergence_detector")
        ll_output = sub_outputs.get("lead_lag_analyzer")
        curr_output = sub_outputs.get("currency_strength_analyzer")
        be_output = sub_outputs.get("bond_equity_analyzer")
        cf_output = sub_outputs.get("commodity_fx_analyzer")

        bullish_score = 0
        bearish_score = 0
        key_findings = []

        # Currency strength
        if curr_output:
            base_strength = self._get(curr_output, "base_strength", 0)
            quote_strength = self._get(curr_output, "quote_strength", 0)
            strength_diff = base_strength - quote_strength

            if strength_diff > 2:
                bullish_score += 1.5
                key_findings.append(f"Base currency strong ({strength_diff:+.1f})")
            elif strength_diff < -2:
                bearish_score += 1.5
                key_findings.append(f"Quote currency strong ({abs(strength_diff):.1f})")

        # Bond-Equity relationship
        if be_output:
            be_signal = self._get(be_output, "signal", "NEUTRAL")
            yields_trend = self._get(be_output, "yields_trend", "STABLE")

            if be_signal == "RISK_ON":
                bullish_score += 1
                key_findings.append("Bond-equity showing risk-on")
            elif be_signal == "RISK_OFF":
                bearish_score += 1
                key_findings.append("Bond-equity showing risk-off")

        # Divergences
        if div_output:
            divergences = self._get(div_output, "active_divergences", [])
            if divergences:
                for div in divergences[:2]:
                    if self._get(div, "direction") == "BULLISH":
                        bullish_score += 0.5
                        key_findings.append(f"Bullish divergence: {self._get(div, 'pair', '')}")
                    else:
                        bearish_score += 0.5
                        key_findings.append(f"Bearish divergence: {self._get(div, 'pair', '')}")

        # Lead-lag
        if ll_output:
            leading_asset = self._get(ll_output, "leading_asset", "")
            if leading_asset:
                key_findings.append(f"Leading: {leading_asset}")

        # Commodity-FX
        if cf_output:
            commodity_signal = self._get(cf_output, "signal", "NEUTRAL")
            if commodity_signal == "BULLISH":
                bullish_score += 0.5
            elif commodity_signal == "BEARISH":
                bearish_score += 0.5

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
            sub_agent_coverage="6/6",
            key_findings=key_findings,
            sub_agent_health={
                "correlation_matrix_analyzer": "OK" if corr_output else "SKIPPED",
                "divergence_detector": "OK" if div_output else "SKIPPED",
                "lead_lag_analyzer": "OK" if ll_output else "SKIPPED",
                "currency_strength_analyzer": "OK" if curr_output else "SKIPPED",
                "bond_equity_analyzer": "OK" if be_output else "SKIPPED",
                "commodity_fx_analyzer": "OK" if cf_output else "SKIPPED",
            },
            timeframe_bias={},
            additional_data={"bullish_score": bullish_score, "bearish_score": bearish_score},
        )
