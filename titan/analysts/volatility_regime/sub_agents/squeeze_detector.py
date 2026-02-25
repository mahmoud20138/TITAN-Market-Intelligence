"""
TITAN MARKET INTELLIGENCE - Squeeze Detector (Sub-Agent 5.3)
Detects Bollinger Band / Keltner Channel squeezes.
"""

import numpy as np
from typing import Dict, Any

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class SqueezeInput(BaseModel):
    """Input for Squeeze Detector."""
    symbol: str
    closes: list[float] = []
    highs: list[float] = []
    lows: list[float] = []


class SqueezeOutput(BaseModel):
    """Output from Squeeze Detector."""
    squeeze_active: bool
    bars_in_squeeze: int
    squeeze_intensity: float  # 0-1
    recently_fired: bool
    fired_direction: str  # "BULLISH" | "BEARISH" | "NEUTRAL"
    bb_width: float
    bb_position: float  # Price position in BB
    confidence: float = 0.5


class SqueezeDetector(SubAgentBase[SqueezeInput, SqueezeOutput]):
    """
    Sub-Agent 5.3: Squeeze Detector

    Detects volatility squeezes:
        - BB inside KC squeeze
        - Squeeze duration
        - Breakout direction

    Squeezes indicate potential explosive moves.
    """

    @property
    def agent_id(self) -> str:
        return "5.3_squeeze_detector"

    def __init__(self, config: dict = None):
        super().__init__()
        self.config = config or {}
        self.bb_period = self.config.get("bb_period", 20)
        self.bb_std = self.config.get("bb_std", 2.0)
        self.kc_period = self.config.get("kc_period", 20)
        self.kc_mult = self.config.get("kc_mult", 1.5)

    def _analyze(self, input_data: SqueezeInput) -> SqueezeOutput:
        """Detect squeeze patterns."""
        closes = np.array(input_data.closes)
        highs = np.array(input_data.highs)
        lows = np.array(input_data.lows)

        if len(closes) < self.bb_period + 1:
            return SqueezeOutput(
                squeeze_active=False,
                bars_in_squeeze=0,
                squeeze_intensity=0.0,
                recently_fired=False,
                fired_direction="NEUTRAL",
                bb_width=0.0,
                bb_position=0.5,
                confidence=0.3,
            )

        # Calculate Bollinger Bands
        sma = np.convolve(closes, np.ones(self.bb_period)/self.bb_period, mode='valid')
        std = np.array([np.std(closes[i:i+self.bb_period]) for i in range(len(closes)-self.bb_period+1)])

        bb_upper = sma + self.bb_std * std
        bb_lower = sma - self.bb_std * std
        bb_width = (bb_upper[-1] - bb_lower[-1]) / sma[-1] * 100

        # Calculate Keltner Channel
        tr = np.zeros(len(closes))
        tr[0] = highs[0] - lows[0]
        for i in range(1, len(closes)):
            tr[i] = max(highs[i] - lows[i], abs(highs[i] - closes[i-1]), abs(lows[i] - closes[i-1]))

        atr = np.convolve(tr, np.ones(self.kc_period)/self.kc_period, mode='valid')
        kc_upper = sma + self.kc_mult * atr
        kc_lower = sma - self.kc_mult * atr

        # Check for squeeze (BB inside KC)
        squeeze_active = bb_upper[-1] < kc_upper[-1] and bb_lower[-1] > kc_lower[-1]

        # Count bars in squeeze
        bars_in_squeeze = 0
        for i in range(-1, -min(20, len(bb_upper)), -1):
            if bb_upper[i] < kc_upper[i] and bb_lower[i] > kc_lower[i]:
                bars_in_squeeze += 1
            else:
                break

        # Calculate intensity (inverse of BB width relative to historical)
        historical_width = np.mean(bb_width[-min(100, len(bb_width)):])
        squeeze_intensity = 1 - min(1, bb_width / historical_width) if historical_width > 0 else 0

        # Check if recently fired
        recently_fired = False
        fired_direction = "NEUTRAL"

        if not squeeze_active and bars_in_squeeze > 0:
            # Just exited squeeze
            recently_fired = True
            # Determine direction based on price action
            if closes[-1] > sma[-1]:
                fired_direction = "BULLISH"
            elif closes[-1] < sma[-1]:
                fired_direction = "BEARISH"

        # BB position
        if bb_upper[-1] != bb_lower[-1]:
            bb_position = (closes[-1] - bb_lower[-1]) / (bb_upper[-1] - bb_lower[-1])
        else:
            bb_position = 0.5

        return SqueezeOutput(
            squeeze_active=squeeze_active,
            bars_in_squeeze=bars_in_squeeze,
            squeeze_intensity=float(squeeze_intensity),
            recently_fired=recently_fired,
            fired_direction=fired_direction,
            bb_width=float(bb_width),
            bb_position=float(bb_position),
            confidence=0.7 if squeeze_active or recently_fired else 0.5,
        )
