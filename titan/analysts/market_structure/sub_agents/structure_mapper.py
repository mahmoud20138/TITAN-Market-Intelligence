"""
TITAN MARKET INTELLIGENCE - Structure Mapper (Sub-Agent 1.4)
Detects market structure: BOS, ChoCH, MSS, trends, ranges.
"""

import numpy as np
from pydantic import BaseModel

from core.agent_framework import SubAgentBase
from models.sub_agent_output import SubAgentInput
from models.enums import Verdict, Timeframe
from data.processors.common import (
    find_swing_highs,
    find_swing_lows,
)


class StructureMapperInput(SubAgentInput):
    """Input for Structure Mapper."""
    # Inherit from SubAgentInput
    pass


class StructureMapperOutput(BaseModel):
    """Output from Structure Mapper."""
    structure_per_tf: dict[str, str]  # {timeframe: BULLISH|BEARISH|NEUTRAL}
    bos_per_tf: dict[str, list]  # Break of Structure markers
    mss_per_tf: dict[str, list]  # Market Structure Shift markers
    current_structure: str  # Overall market structure
    trend_alignment: str  # ALIGN|DISAGREE|NEUTRAL


class StructureMapper(SubAgentBase[StructureMapperInput, StructureMapperOutput]):
    """
    Sub-Agent 1.4: Structure Mapper

    Detects classical market structure patterns.

    INPUT: OHLCV candles (multiple timeframes)
    PROCESS:
        - Identify swing highs and lows
        - Detect BOS (Break of Structure)
        - Detect ChoCH (Change of Character)
        - Detect MSS (Market Structure Shift)
        - Classify overall structure (trending/ranging)
    OUTPUT: Structure per TF, BOS/MSS markers, trend alignment
    """

    @property
    def agent_id(self) -> str:
        return "1.4_structure_mapper"

    def _analyze(self, input_data: StructureMapperInput) -> StructureMapperOutput:
        """
        Pure analysis logic for structure mapping.
        """
        structure_per_tf = {}
        bos_per_tf = {}
        mss_per_tf = {}

        # Process each timeframe
        for tf_str, candles in input_data.market_data.candles_by_tf.items():
            if len(candles) < 10:
                continue

            highs = candles["high"]
            lows = candles["low"]
            closes = candles["close"]

            # Find swing points
            swing_highs = find_swing_highs(highs)
            swing_lows = find_swing_lows(lows)

            # Detect BOS (Break of Structure)
            bullish_bos = []
            bearish_bos = []

            # Bullish BOS: Close above previous swing high
            for i in range(len(swing_highs)):
                swing_idx = swing_highs[i]
                # Check if price broke above this swing high
                if swing_idx + 1 < len(closes):
                    for j in range(swing_idx + 1, len(closes)):
                        if closes[j] > highs[swing_idx]:
                            bullish_bos.append({
                                "index": swing_idx,
                                "price": highs[swing_idx],
                                "break_index": j,
                                "break_price": closes[j],
                            })
                            break

            # Bearish BOS: Close below previous swing low
            for i in range(len(swing_lows)):
                swing_idx = swing_lows[i]
                # Check if price broke below this swing low
                if swing_idx + 1 < len(closes):
                    for j in range(swing_idx + 1, len(closes)):
                        if closes[j] < lows[swing_idx]:
                            bearish_bos.append({
                                "index": swing_idx,
                                "price": lows[swing_idx],
                                "break_index": j,
                                "break_price": closes[j],
                            })
                            break

            # Detect MSS (Market Structure Shift)
            # MSS occurs when price breaks through a swing level,
            # retraces slightly, then continues in new direction
            mss = []

            for bos in bullish_bos:
                if bos["break_index"] + 1 >= len(closes):
                    continue

                # Check for pullback after BOS
                for j in range(bos["break_index"] + 1, min(bos["break_index"] + 10, len(closes))):
                    # Pullback near the broken level (within 20% of range)
                    pullback_range = (highs[bos["break_index"] - 5 : bos["break_index"] + 5])
                    pullback_low = np.min(pullback_range)

                    if abs(closes[j] - pullback_low) < (highs[bos["break_index"]] - pullback_low) * 0.2:
                        # Pullback detected
                        if closes[j] > closes[bos["break_index"]]:
                            # Continuation higher - MSS confirmed
                            mss.append({
                                "type": "BULLISH_MSS",
                                "old_high": bos["price"],
                                "mss_index": j,
                            })

            for bos in bearish_bos:
                if bos["break_index"] + 1 >= len(closes):
                    continue

                pullback_range = (lows[bos["break_index"] - 5 : bos["break_index"] + 5])
                pullback_high = np.max(pullback_range)

                if abs(closes[j] - pullback_high) < (pullback_high - lows[bos["break_index"]]) * 0.2:
                    if closes[j] < closes[bos["break_index"]]:
                        mss.append({
                            "type": "BEARISH_MSS",
                            "old_low": bos["price"],
                            "mss_index": j,
                        })

            # Determine structure for this timeframe
            if len(bullish_bos) > len(bearish_bos) * 1.5:
                structure = "BULLISH"
            elif len(bearish_bos) > len(bullish_bos) * 1.5:
                structure = "BEARISH"
            else:
                structure = "NEUTRAL"

            structure_per_tf[tf_str] = structure
            bos_per_tf[tf_str] = bullish_bos + bearish_bos
            mss_per_tf[tf_str] = mss

        # Determine trend alignment across timeframes
        bullish_tfs = sum(1 for s in structure_per_tf.values() if s == "BULLISH")
        bearish_tfs = sum(1 for s in structure_per_tf.values() if s == "BEARISH")

        if bullish_tfs >= len(structure_per_tf) * 0.6:
            trend_alignment = "BULLISH"
        elif bearish_tfs >= len(structure_per_tf) * 0.6:
            trend_alignment = "BEARISH"
        else:
            trend_alignment = "NEUTRAL"

        return StructureMapperOutput(
            structure_per_tf=structure_per_tf,
            bos_per_tf=bos_per_tf,
            mss_per_tf=mss_per_tf,
            current_structure=trend_alignment,
            trend_alignment=trend_alignment,
        )
