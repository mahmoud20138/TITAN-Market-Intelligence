"""
TITAN MARKET INTELLIGENCE - Order Block Detector (Sub-Agent 1.1)
Detects institutional order blocks from OHLCV data.
"""

import logging
import numpy as np
from typing import Optional

from core.agent_framework import SubAgentBase
from models.sub_agent_output import (
    OBDetectorInput,
    OBDetectorOutput,
    OrderBlock,
)
from models.enums import Timeframe, Verdict
from data.processors.common import (
    calculate_atr,
    find_swing_highs,
    find_swing_lows,
    is_bullish_candle,
    is_bearish_candle,
    calculate_body,
    detect_displacement,
)
from core.constants import (
    DEFAULT_OB_MIN_DISPLACEMENT_ATR,
    DEFAULT_OB_LOOKBACK_BARS,
    DEFAULT_OB_MAX_AGE_BARS,
    DEFAULT_SWING_LEFT_BARS,
    DEFAULT_SWING_RIGHT_BARS,
)


class OrderBlockDetector(SubAgentBase[OBDetectorInput, OBDetectorOutput]):
    """
    Sub-Agent 1.1: Order Block Detector

    Detects institutional order blocks from OHLCV data.

    INPUT: OHLCV candles (multiple timeframes)
    PROCESS:
        - Find last opposing candle before displacement move
        - Refine OB to single candle body (Refined OB)
        - Grade each OB based on confluence
        - Track mitigation status
        - Multi-timeframe alignment detection

    OUTPUT: Active OBs (bullish/bearish), nearest OBs, density score
    """

    @property
    def agent_id(self) -> str:
        return "1.1_order_block_detector"

    def __init__(self, config: dict = None):
        """Initialize Order Block Detector."""
        super().__init__()

        self.config = config or {}
        self.min_displacement_atr = self.config.get(
            "min_displacement_atr", DEFAULT_OB_MIN_DISPLACEMENT_ATR
        )
        self.lookback_bars = self.config.get(
            "lookback_bars", DEFAULT_OB_LOOKBACK_BARS
        )
        self.max_ob_age_bars = self.config.get(
            "max_ob_age_bars", DEFAULT_OB_MAX_AGE_BARS
        )
        self.swing_left_bars = self.config.get(
            "swing_left_bars", DEFAULT_SWING_LEFT_BARS
        )
        self.swing_right_bars = self.config.get(
            "swing_right_bars", DEFAULT_SWING_RIGHT_BARS
        )

    def _analyze(self, input_data: OBDetectorInput) -> OBDetectorOutput:
        """
        Pure analysis logic. No logging, no error handling.
        The base class handles all of that.
        """
        import numpy as np

        bullish_obs = []
        bearish_obs = []

        # Process each timeframe
        for tf_str, candles in input_data.candles_by_tf.items():
            # Validate we have OHLCV columns
            if len(candles) == 0:
                continue

            # Calculate ATR
            atr = calculate_atr(
                candles["high"], candles["low"], candles["close"]
            )

            # Find displacement
            displacement = detect_displacement(
                candles, atr, self.min_displacement_atr
            )

            # Find swing points
            swing_highs = find_swing_highs(
                candles["high"], self.swing_left_bars, self.swing_right_bars
            )
            swing_lows = find_swing_lows(
                candles["low"], self.swing_left_bars, self.swing_right_bars
            )

            # Identify bullish OBs
            # Last BEARISH candle before BULLISH displacement
            bullish = is_bullish_candle(candles["open"], candles["close"])
            bearish = is_bearish_candle(candles["open"], candles["close"])

            # Scan for bullish OBs (bearish candle before bullish displacement)
            for i in range(1, len(candles) - 1):
                if not bullish[i]:
                    continue

                # Check if followed by bullish displacement
                displacement_start = -1
                for j in range(i, min(len(candles), i + 10)):
                    if bullish[j] and displacement[j]:
                        displacement_start = j
                        break

                if displacement_start == -1 or displacement_start <= i:
                    continue

                # Found displacement after this candle
                # Check if displacement is sustained (3+ bars)
                has_displacement = np.all(
                    displacement[displacement_start:displacement_start + 3]
                )

                if has_displacement and i < len(candles) - 1:
                    # This is a bullish OB
                    ob = OrderBlock(
                        timeframe=Timeframe(tf_str),
                        direction="BULLISH",
                        price_high=float(candles["high"][i]),
                        price_low=float(candles["low"][i]),
                        age_candles=len(candles) - i - 1,
                    )

                    # Grade OB
                    ob.grade = self._grade_order_block(ob, candles, i, atr)

                    bullish_obs.append(ob)

            # Scan for bearish OBs (bullish candle before bearish displacement)
            for i in range(1, len(candles) - 1):
                if not bearish[i]:
                    continue

                displacement_start = -1
                for j in range(i, min(len(candles), i + 10)):
                    if bearish[j] and displacement[j]:
                        displacement_start = j
                        break

                if displacement_start == -1 or displacement_start <= i:
                    continue

                has_displacement = np.all(
                    displacement[displacement_start:displacement_start + 3]
                )

                if has_displacement and i < len(candles) - 1:
                    ob = OrderBlock(
                        timeframe=Timeframe(tf_str),
                        direction="BEARISH",
                        price_high=float(candles["high"][i]),
                        price_low=float(candles["low"][i]),
                        age_candles=len(candles) - i - 1,
                    )

                    ob.grade = self._grade_order_block(ob, candles, i, atr)
                    bearish_obs.append(ob)

        # Find nearest OBs to current price
        current_price = input_data.current_price

        nearest_bullish = self._find_nearest(bullish_obs, current_price)
        nearest_bearish = self._find_nearest(bearish_obs, current_price)

        # Calculate OB density score
        total_obs = len(bullish_obs) + len(bearish_obs)
        density_score = min(1.0, total_obs / 100)  # Normalize

        return OBDetectorOutput(
            bullish_obs=bullish_obs,
            bearish_obs=bearish_obs,
            nearest_bullish=nearest_bullish,
            nearest_bearish=nearest_bearish,
            ob_density_score=density_score,
        )

    def _grade_order_block(self, ob: OrderBlock, candles: np.ndarray, ob_index: int, atr: np.ndarray) -> str:
        """
        Grade order block based on confluence factors.

        Grade A: OB + FVG overlap + liquidity sweep prior + HTF alignment
        Grade B: OB + one confluence factor
        Grade C: OB alone (lowest priority)
        """
        score = 0  # Start at C

        # Check for FVG overlap (would need FVG detector output)
        # For now, grade based on size and recency

        body_size = abs(ob.price_high - ob.price_low)
        avg_atr = np.mean(atr[max(0, ob_index):ob_index + 5]) if len(atr) > 0 else 0

        # Larger body in higher volatility context = higher probability OB
        if avg_atr > 0 and body_size / avg_atr > 0.5:
            score += 1

        # More recent OBs are more relevant
        if ob.age_candles < 50:
            score += 1

        # Grade mapping
        if score >= 3:
            return "A"
        elif score >= 2:
            return "B"
        else:
            return "C"

    def _find_nearest(self, obs_list: list[OrderBlock], price: float) -> Optional[OrderBlock]:
        """Find the nearest order block to current price."""
        if not obs_list:
            return None

        # Find OB with closest price
        nearest = min(
            obs_list,
            key=lambda ob: min(
                abs(price - ob.price_high),
                abs(price - ob.price_low)
            )
        )

        return nearest
