"""
TITAN MARKET INTELLIGENCE - Volatility Regime Detector (Sub-Agent 5.5)
Classifies current volatility regime.
"""

import numpy as np
from typing import Dict, Any

from core.agent_framework import SubAgentBase
from pydantic import BaseModel
from models.enums import VolRegime


class RegimeInput(BaseModel):
    """Input for Volatility Regime Detector."""
    symbol: str
    atr_percentile: float = 50.0
    vix_level: float = 20.0
    squeeze_active: bool = False


class RegimeOutput(BaseModel):
    """Output from Volatility Regime Detector."""
    regime: VolRegime
    regime_score: float  # -1 to 1
    regime_duration_days: int = 0
    transition_probability: float = 0.0
    next_likely_regime: VolRegime = VolRegime.NORMAL
    confidence: float = 0.5


class VolatilityRegimeDetector(SubAgentBase[RegimeInput, RegimeOutput]):
    """
    Sub-Agent 5.5: Volatility Regime Detector

    Classifies volatility regime:
        - LOW: Complacency, low opportunity
        - NORMAL: Normal trading conditions
        - HIGH: Elevated volatility
        - EXTREME: Crisis/panic conditions
        - COMPRESSION: Pre-breakout squeeze
    """

    @property
    def agent_id(self) -> str:
        return "5.5_volatility_regime_detector"

    def __init__(self, config: dict = None):
        super().__init__()
        self.config = config or {}

    def _analyze(self, input_data: RegimeInput) -> RegimeOutput:
        """Detect current volatility regime."""
        atr_pct = input_data.atr_percentile
        vix = input_data.vix_level
        squeeze = input_data.squeeze_active

        # Calculate regime score
        # ATR contribution
        atr_score = (atr_pct - 50) / 50  # -1 to 1

        # VIX contribution
        vix_score = (vix - 20) / 20  # Centered at 20
        vix_score = max(-1, min(1, vix_score))

        # Combined score
        regime_score = (atr_score + vix_score) / 2

        # Determine regime
        if squeeze:
            regime = VolRegime.COMPRESSION
        elif vix > 35 or atr_pct > 90:
            regime = VolRegime.EXTREME
        elif vix > 25 or atr_pct > 70:
            regime = VolRegime.HIGH
        elif vix < 12 or atr_pct < 20:
            regime = VolRegime.LOW
        else:
            regime = VolRegime.NORMAL

        # Estimate regime duration (simplified)
        duration = 15 if regime == VolRegime.NORMAL else 5

        # Transition probability
        if regime == VolRegime.EXTREME:
            trans_prob = 0.7  # High chance of transitioning from extreme
            next_regime = VolRegime.HIGH
        elif regime == VolRegime.LOW:
            trans_prob = 0.3
            next_regime = VolRegime.NORMAL
        elif regime == VolRegime.COMPRESSION:
            trans_prob = 0.5
            next_regime = VolRegime.HIGH
        else:
            trans_prob = 0.2
            next_regime = VolRegime.NORMAL

        return RegimeOutput(
            regime=regime,
            regime_score=float(regime_score),
            regime_duration_days=duration,
            transition_probability=float(trans_prob),
            next_likely_regime=next_regime,
            confidence=0.7,
        )
