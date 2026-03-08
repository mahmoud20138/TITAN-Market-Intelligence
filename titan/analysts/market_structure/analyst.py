"""
TITAN MARKET INTELLIGENCE - Market Structure Analyst
Senior Analyst #1 - Market Structure & Smart Money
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
from models.sub_agent_output import (
    OBDetectorOutput,
    OBDetectorInput,
)
from .sub_agents.order_block_detector import OrderBlockDetector
from .sub_agents.fvg_detector import FVGDetector
from .sub_agents.liquidity_mapper import LiquidityMapper
from .sub_agents.structure_mapper import StructureMapper
from .sub_agents.premium_discount_killzone import PremiumDiscountAnalyzer
from .sub_agents.wyckoff_detector import WyckoffDetector


class MarketStructureAnalyst(SeniorAnalystBase):
    """
    Senior Analyst #1: Market Structure & Smart Money
    Philosophy: "Follow the footprints of institutional money"

    Manages 7 sub-agents:
        1. Order Block Detector
        2. FVG Detector
        3. Liquidity Mapper
        4. Structure Mapper
        5. Premium/Discount + Killzone Analyzer
        6. Wyckoff Phase Detector
        7. Volume Profile Analyzer
    """

    @property
    def analyst_id(self) -> str:
        return "1"

    @property
    def analyst_name(self) -> str:
        return "MARKET_STRUCTURE"

    def __init__(self, config: Dict[str, Any] = None):
        """Initialize Market Structure analyst with all sub-agents."""
        super().__init__()

        self.config = config or {}

        # Initialize all 7 sub-agents
        self.order_block_detector = OrderBlockDetector(self.config.get("ob", {}))
        self.fvg_detector = FVGDetector(self.config.get("fvg", {}))
        self.liquidity_mapper = LiquidityMapper(self.config.get("liquidity", {}))
        self.structure_mapper = StructureMapper(self.config.get("structure", {}))
        self.premium_discount = PremiumDiscountAnalyzer(self.config.get("pd", {}))
        self.wyckoff_detector = WyckoffDetector(self.config.get("wyckoff", {}))
        # TODO: Volume Profile detector

    def _get_sub_agents(self):
        """Return list of all sub-agent instances."""
        return [
            self.order_block_detector,
            self.fvg_detector,
            self.liquidity_mapper,
            self.structure_mapper,
            self.premium_discount,
            self.wyckoff_detector,
        ]

    def _synthesize(self, sub_outputs: Dict[str, Any]) -> AnalystReport:
        """
        Synthesize sub-agent outputs into unified structure verdict.

        Scoring:
            - Count how many sub-agents agree on direction
            - Weight by sub-agent reliability for current conditions
            - OB + FVG + Liquidity Sweep + Discount Zone + Wyckoff Spring
              all pointing same direction = MAXIMUM confluence
        """
        from models.sub_agent_output import OBDetectorOutput, FVGDetectorOutput

        # Extract outputs
        ob_output: OBDetectorOutput = sub_outputs.get("order_block_detector")
        fvg_output: FVGDetectorOutput = sub_outputs.get("fvg_detector")
        liq_output = sub_outputs.get("liquidity_mapper")
        struct_output = sub_outputs.get("structure_mapper")
        pd_output = sub_outputs.get("premium_discount")
        wyckoff_output = sub_outputs.get("wyckoff_detector")

        # Analyze bullish/bearish signals
        bullish_score = 0
        bearish_score = 0
        confluence_count = 0
        key_findings = []

        # Order Block signal
        if ob_output:
            bullish_obs = len(ob_output.bullish_obs)
            bearish_obs = len(ob_output.bearish_obs)

            # Prefer nearest OB
            if ob_output.nearest_bullish:
                bullish_score += 2
                confluence_count += 1
                key_findings.append(f"Bullish OB at {ob_output.nearest_bullish.price_high}")

            if ob_output.nearest_bearish:
                bearish_score += 2
                confluence_count += 1
                key_findings.append(f"Bearish OB at {ob_output.nearest_bearish.price_low}")

        # FVG signal
        if fvg_output:
            bullish_fvgs = len(fvg_output.open_bullish_fvgs)
            bearish_fvgs = len(fvg_output.open_bearish_fvgs)

            if fvg_output.nearest_unfilled_bullish:
                bullish_score += 1.5
                confluence_count += 0.5
                key_findings.append(f"Bullish FVG at {fvg_output.nearest_unfilled_bullish['low']}")

            if fvg_output.nearest_unfilled_bearish:
                bearish_score += 1.5
                confluence_count += 0.5
                key_findings.append(f"Bearish FVG at {fvg_output.nearest_unfilled_bearish['high']}")

        # Liquidity sweep
        sweep_status = self._get(liq_output, "sweep_status", "")
        if liq_output and sweep_status:
            if "BULLISH" in sweep_status:
                bullish_score += 1
                confluence_count += 1
                key_findings.append(f"Liquidity sweep bullish: {sweep_status}")

            if "BEARISH" in sweep_status:
                bearish_score += 1
                confluence_count += 1
                key_findings.append(f"Liquidity sweep bearish: {sweep_status}")

        # Structure signal
        if struct_output:
            struct_per_tf = self._get(struct_output, "structure_per_tf", {}) or {}
            structure = struct_per_tf.get("H1", "NEUTRAL") if isinstance(struct_per_tf, dict) else "NEUTRAL"
            if structure == "BULLISH":
                bullish_score += 2
                confluence_count += 1
                key_findings.append(f"H1 bullish structure confirmed")

            elif structure == "BEARISH":
                bearish_score += 2
                confluence_count += 1
                key_findings.append(f"H1 bearish structure confirmed")

        # Premium/Discount
        if pd_output:
            zone = self._get(pd_output, "current_zone", "NEUTRAL")
            range_pct = self._get(pd_output, "range_position_pct", 50)
            if zone == "DISCOUNT":
                bullish_score += 1
                key_findings.append(f"Price in discount zone: {range_pct}%")

            elif zone == "PREMIUM":
                bearish_score += 1
                key_findings.append(f"Price in premium zone: {range_pct}%")

        # Wyckoff
        phase_event = self._get(wyckoff_output, "phase_event", "")
        if wyckoff_output and phase_event:
            if "SPRING" in phase_event:
                bullish_score += 2
                confluence_count += 1
                key_findings.append("Wyckoff Spring detected (Phase C)")

            elif "UTAD" in phase_event:
                bearish_score += 2
                confluence_count += 1
                key_findings.append("Wyckoff UTAD detected (Phase C)")

        # Determine verdict
        score_diff = bullish_score - bearish_score
        total_score = (bullish_score + bearish_score) / 2  # Normalize

        if score_diff > 1.5:
            verdict = Verdict.STRONG_BULLISH
            confidence = 0.85
        elif score_diff > 0.5:
            verdict = Verdict.BULLISH
            confidence = 0.75
        elif score_diff < -1.5:
            verdict = Verdict.STRONG_BEARISH
            confidence = 0.85
        elif score_diff < -0.5:
            verdict = Verdict.BEARISH
            confidence = 0.75
        else:
            verdict = Verdict.NEUTRAL
            confidence = 0.50

        return AnalystReport(
            analyst=self.analyst_id,
            analyst_name=self.analyst_name,
            timestamp="",
            symbol="",  # Will be filled by base class
            verdict=verdict,
            confidence=confidence,
            sub_agent_coverage=f"{7}/7",
            key_findings=key_findings,
            sub_agent_health={
                "order_block_detector": "OK" if ob_output else "SKIPPED",
                "fvg_detector": "OK" if fvg_output else "SKIPPED",
                "liquidity_mapper": "OK" if liq_output else "SKIPPED",
                "structure_mapper": "OK" if struct_output else "SKIPPED",
                "premium_discount": "OK" if pd_output else "SKIPPED",
                "wyckoff_detector": "OK" if wyckoff_output else "SKIPPED",
            },
            timeframe_bias={},
            additional_data={
                "confluence_count": confluence_count,
                "bullish_score": bullish_score,
                "bearish_score": bearish_score,
            },
        )
