"""
TITAN MARKET INTELLIGENCE - Wyckoff Detector (Sub-Agent 1.6)
Detects Wyckoff schematic phases (Accumulation/Distribution).
"""

import numpy as np

from core.agent_framework import SubAgentBase
from models.sub_agent_output import SubAgentInput, WyckoffPhase
from models.enums import Timeframe
from data.processors.common import (
    find_swing_highs,
    find_swing_lows,
)
from core.constants import WYCKOFF_PHASE_A, WYCKOFF_PHASE_B, WYCKOFF_PHASE_C


class WyckoffDetectorInput(SubAgentInput):
    """Input for Wyckoff Detector."""
    pass


class WyckoffDetector(SubAgentBase[WyckoffDetectorInput, WyckoffPhase]):
    """
    Sub-Agent 1.6: Wyckoff Phase Detector

    Identifies institutional accumulation/distribution phases.

    INPUT: OHLCV candles (multiple timeframes)
    PROCESS:
        - Detect consolidation vs trending phases
        - Identify phase A-E (Spring/UTAD/markup/markdown)
        - Detect volume confirmation of phases
        - Key price levels per phase
    OUTPUT: Current schematic type, phase, key levels, phase confidence
    """

    @property
    def agent_id(self) -> str:
        return "1.6_wyckoff_detector"

    def _analyze(self, input_data: WyckoffDetectorInput) -> WyckoffPhase:
        """
        Pure analysis logic for Wyckoff detection.
        """
        # Use H1/H4 for Wyckoff analysis
        h4_candles = input_data.market_data.candles_by_tf.get("H4")
        h1_candles = input_data.market_data.candles_by_tf.get("H1")

        candles = h4_candles if h4_candles is not None and len(h4_candles) > 0 else h1_candles

        if candles is None or len(candles) < 50:
            return WyckoffPhase(
                schematic="NEUTRAL",
                current_phase="UNKNOWN",
                phase_event="INSUFFICIENT_DATA",
                phase_confidence=0.0,
                volume_confirmed=False,
                key_levels={},
                composite_man_action="NEUTRAL",
                expected_next="ANALYZING",
            )

        closes = candles["close"]
        highs = candles["high"]
        lows = candles["low"]
        volumes = candles.get("volume", np.ones(len(closes)))  # Fallback if no volume

        # Calculate volatility for consolidation detection
        returns = np.diff(np.log(closes))
        volatility = np.std(returns[-20:]) if len(returns) >= 20 else 0
        avg_volatility = np.std(returns) if len(returns) >= 50 else 0

        # Determine if in consolidation or trending
        is_consolidating = volatility < avg_volatility * 0.5

        # Detect phases based on price action
        current_phase = "UNKNOWN"
        phase_event = "NEUTRAL"
        phase_confidence = 0.5
        volume_confirmed = False
        key_levels = {}

        if is_consolidating:
            # Check for Spring (Phase C) in accumulation
            recent_highs = find_swing_highs(highs)
            recent_lows = find_swing_lows(lows)

            if len(recent_highs) >= 2 and len(recent_lows) >= 2:
                # Get last swing low (potential spring level)
                last_swing_low = recent_lows[-1]
                last_swing_low_idx = -1

                if len(lows) > 0:
                    last_swing_low_idx = np.where(lows == last_swing_low)[0][-1]

                if last_swing_low_idx >= 3:
                    # Check if price dipped below and recovered (Spring)
                    dip_idx = np.argmin(lows[last_swing_low_idx - 3:last_swing_low_idx + 5])
                    dip_level = lows[last_swing_low_idx - 3 + dip_idx]

                    # Check for recovery
                    if len(closes) > last_swing_low_idx + 5:
                        after_dip = closes[last_swing_low_idx + 5:]
                        if len(after_dip) > 0 and after_dip[0] > dip_level:
                            # Spring detected!
                            current_phase = WYCKOFF_PHASE_C
                            phase_event = "SPRING"
                            phase_confidence = 0.7
                            key_levels = {"spring_level": dip_level}
                            volume_confirmed = volumes[last_swing_low_idx - 3 + dip_idx + 5] > volumes[last_swing_low_idx - 3 + dip_idx]

        else:
            # Trending - check for UTAD or SOW (Phase B/D)
            recent_returns = returns[-20:] if len(returns) >= 20 else []

            if len(recent_returns) > 0:
                avg_return = np.mean(recent_returns)
                last_return = recent_returns[-1]

                if avg_return > 0:
                    # Upward trend
                    if last_return < avg_return * 0.5:
                        # Pullback in uptrend = UTAD (Phase B)
                        current_phase = WYCKOFF_PHASE_B
                        phase_event = "UTAD_PULLBACK"
                        phase_confidence = 0.6
                    else:
                        # Markup = Phase D
                        current_phase = WYCKOFF_PHASE_D
                        phase_event = "MARKUP"
                        phase_confidence = 0.5
                        key_levels = {"retest_level": closes[-10]}

                elif avg_return < 0:
                    # Downward trend
                    if last_return > avg_return * 0.5:
                        # Pullback in downtrend = SOW (Phase B)
                        current_phase = WYCKOFF_PHASE_B
                        phase_event = "SOW_PULLBACK"
                        phase_confidence = 0.6
                    else:
                        # Markdown = Phase D
                        current_phase = WYCKOFF_PHASE_D
                        phase_event = "MARKDOWN"
                        phase_confidence = 0.5
                        key_levels = {"retest_level": closes[-10]}

        # Determine schematic
        if current_phase == WYCKOFF_PHASE_C and avg_return > 0:
            schematic = "ACCUMULATION"
            composite_man_action = "ACCUMULATING"
            expected_next = "MARKUP"
        elif current_phase == WYCKOFF_PHASE_D:
            schematic = "DISTRIBUTION"
            composite_man_action = "DISTRIBUTING"
            expected_next = "REACCUMULATION"
        elif current_phase == WYCKOFF_PHASE_B:
            if avg_return > 0:
                schematic = "ACCUMULATION"
                composite_man_action = "ACCUMULATING"
                expected_next = "MARKUP"
            else:
                schematic = "DISTRIBUTION"
                composite_man_action = "DISTRIBUTING"
                expected_next = "MARKDOWN"
        else:
            schematic = "NEUTRAL"
            composite_man_action = "NEUTRAL"
            expected_next = "ANALYZING"

        return WyckoffPhase(
            schematic=schematic,
            current_phase=current_phase,
            phase_event=phase_event,
            phase_confidence=phase_confidence,
            volume_confirmed=volume_confirmed,
            key_levels=key_levels,
            composite_man_action=composite_man_action,
            expected_next=expected_next,
        )
