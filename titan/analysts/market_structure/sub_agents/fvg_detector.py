"""
TITAN MARKET INTELLIGENCE - Fair Value Gap Detector (Sub-Agent 1.2)
Detects Fair Value Gaps in price action.
"""

import numpy as np

from core.agent_framework import SubAgentBase
from models.sub_agent_output import (
    FVGDetectorInput,
    FVGDetectorOutput,
    FVG,
)
from models.enums import Timeframe
from core.constants import DEFAULT_FVG_MIN_SIZE_PIPS


class FVGDetector(SubAgentBase[FVGDetectorInput, FVGDetectorOutput]):
    """
    Sub-Agent 1.2: Fair Value Gap Detector

    Detects FVGs where price "gaps" between candles without trading.
    INPUT: OHLCV candles (multiple timeframes)
    PROCESS:
        - Identify large body candles
        - Check if next candle gaps the body
        - Calculate consequent 50% fill level
        - Track fill status
        - Detect FVG+OB confluence zones
    OUTPUT: Open FVGs, nearest unfilled, confluence zones
    """

    @property
    def agent_id(self) -> str:
        return "1.2_fvg_detector"

    def __init__(self, config: dict = None):
        """Initialize FVG Detector."""
        super().__init__()

        self.config = config or {}
        self.min_gap_size_pips = self.config.get(
            "min_gap_size_pips", DEFAULT_FVG_MIN_SIZE_PIPS
        )

    def _analyze(self, input_data: FVGDetectorInput) -> FVGDetectorOutput:
        """
        Pure analysis logic for FVG detection.
        """
        open_bullish_fvgs = []
        open_bearish_fvgs = []

        # Process each timeframe
        for tf_str, candles in input_data.candles_by_tf.items():
            if len(candles) < 3:
                continue

            # Calculate candle bodies
            bodies = np.abs(candles["close"] - candles["open"])
            avg_body = np.mean(bodies)

            # Large body threshold = 1.5x average
            large_body_threshold = avg_body * 1.5

            # Find large body candles
            large_bullish = (
                candles["close"] > candles["open"]
            ) & (bodies > large_body_threshold)

            large_bearish = (
                candles["close"] < candles["open"]
            ) & (bodies > large_body_threshold)

            # Detect bullish FVGs
            # Large bullish candle leaves gap below
            for i in range(1, len(candles)):
                if not large_bullish[i-1]:
                    continue

                # Check if candle i gaps below previous candle
                prev_high = candles["high"][i-1]
                current_low = candles["low"][i]

                if current_low > prev_high:
                    gap_size = current_low - prev_high

                    # Check if gap size meets minimum
                    if gap_size >= self.min_gap_size_pips * 0.0001:
                        fvg = FVG(
                            timeframe=Timeframe(tf_str),
                            direction="BULLISH",
                            price_high=current_low,
                            price_low=prev_high,
                            age_candles=len(candles) - i,
                            fill_status="OPEN",
                        )
                        open_bullish_fvgs.append(fvg)

            # Detect bearish FVGs
            # Large bearish candle leaves gap above
            for i in range(1, len(candles)):
                if not large_bearish[i-1]:
                    continue

                prev_low = candles["low"][i-1]
                current_high = candles["high"][i]

                if current_high < prev_low:
                    gap_size = prev_low - current_high

                    if gap_size >= self.min_gap_size_pips * 0.0001:
                        fvg = FVG(
                            timeframe=Timeframe(tf_str),
                            direction="BEARISH",
                            price_high=prev_low,
                            price_low=current_high,
                            age_candles=len(candles) - i,
                            fill_status="OPEN",
                        )
                        open_bearish_fvgs.append(fvg)

        # Find nearest unfilled FVGs
        nearest_bullish = None
        nearest_bearish = None

        if open_bullish_fvgs:
            current_price = input_data.current_price
            nearest_bullish = min(
                [f for f in open_bullish_fvgs if f.fill_status == "OPEN"],
                key=lambda f: min(
                    abs(current_price - f.price_high),
                    abs(current_price - f.price_low)
                )
            )

        if open_bearish_fvgs:
            current_price = input_data.current_price
            nearest_bearish = min(
                [f for f in open_bearish_fvgs if f.fill_status == "OPEN"],
                key=lambda f: min(
                    abs(current_price - f.price_high),
                    abs(current_price - f.price_low)
                )
            )

        # Determine total imbalance
        bull_count = len(open_bullish_fvgs)
        bear_count = len(open_bearish_fvgs)

        if bull_count > bear_count * 1.5:
            imbalance = "BULLISH"
        elif bear_count > bull_count * 1.5:
            imbalance = "BEARISH"
        else:
            imbalance = "NEUTRAL"

        # TODO: Check for FVG+OB confluence zones
        # This requires OB detector output - will be handled at analyst level

        return FVGDetectorOutput(
            open_bullish_fvgs=open_bullish_fvgs,
            open_bearish_fvgs=open_bearish_fvgs,
            nearest_unfilled_bullish={
                "price_high": nearest_bullish.price_high,
                "price_low": nearest_bullish.price_low,
            } if nearest_bullish else None,
            nearest_unfilled_bearish={
                "price_high": nearest_bearish.price_high,
                "price_low": nearest_bearish.price_low,
            } if nearest_bearish else None,
            fvg_ob_confluences=[],
            total_open_imbalance=imbalance,
        )
