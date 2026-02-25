"""
TITAN MARKET INTELLIGENCE - ATR Analyzer (Sub-Agent 5.1)
Analyzes Average True Range for volatility assessment.
"""

import numpy as np
from typing import Dict, Any

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class ATRInput(BaseModel):
    """Input for ATR Analyzer."""
    symbol: str
    highs: list[float] = []
    lows: list[float] = []
    closes: list[float] = []
    period: int = 14


class ATROutput(BaseModel):
    """Output from ATR Analyzer."""
    current_atr: float
    atr_percentile: float  # Historical percentile
    atr_percent: float  # ATR as % of price
    trend: str  # "RISING" | "STABLE" | "FALLING"
    normalized_atr: float  # ATR / price * 100
    volatility_regime: str  # "LOW" | "NORMAL" | "HIGH"
    confidence: float = 0.5


class ATRAnalyzer(SubAgentBase[ATRInput, ATROutput]):
    """
    Sub-Agent 5.1: ATR Analyzer

    Analyzes Average True Range:
        - Current ATR level
        - Historical percentile
        - Trend direction
        - Volatility regime
    """

    @property
    def agent_id(self) -> str:
        return "5.1_atr_analyzer"

    def __init__(self, config: dict = None):
        super().__init__()
        self.config = config or {}

    def _analyze(self, input_data: ATRInput) -> ATROutput:
        """Analyze ATR for volatility assessment."""
        highs = np.array(input_data.highs)
        lows = np.array(input_data.lows)
        closes = np.array(input_data.closes)
        period = input_data.period

        if len(closes) < period + 1:
            return ATROutput(
                current_atr=0.0,
                atr_percentile=50.0,
                atr_percent=0.0,
                trend="STABLE",
                normalized_atr=0.0,
                volatility_regime="NORMAL",
                confidence=0.3,
            )

        # Calculate True Range
        tr = np.zeros(len(closes))
        tr[0] = highs[0] - lows[0]

        for i in range(1, len(closes)):
            hl = highs[i] - lows[i]
            hc = abs(highs[i] - closes[i-1])
            lc = abs(lows[i] - closes[i-1])
            tr[i] = max(hl, hc, lc)

        # Calculate ATR (EMA of TR)
        multiplier = 2 / (period + 1)
        atr = np.zeros(len(closes))
        atr[period-1] = np.mean(tr[:period])

        for i in range(period, len(closes)):
            atr[i] = tr[i] * multiplier + atr[i-1] * (1 - multiplier)

        current_atr = atr[-1]
        current_price = closes[-1]

        # Calculate percentile
        lookback = min(252, len(atr))
        historical_atr = atr[-lookback:]
        percentile = (np.sum(historical_atr < current_atr) / len(historical_atr)) * 100

        # ATR as percentage of price
        atr_percent = (current_atr / current_price) * 100 if current_price > 0 else 0

        # Determine trend
        atr_short = atr[-5:].mean()
        atr_long = atr[-20:].mean() if len(atr) >= 20 else atr_short

        if atr_short > atr_long * 1.2:
            trend = "RISING"
        elif atr_short < atr_long * 0.8:
            trend = "FALLING"
        else:
            trend = "STABLE"

        # Determine regime
        if percentile < 20:
            regime = "LOW"
        elif percentile > 80:
            regime = "HIGH"
        else:
            regime = "NORMAL"

        return ATROutput(
            current_atr=float(current_atr),
            atr_percentile=float(percentile),
            atr_percent=float(atr_percent),
            trend=trend,
            normalized_atr=float(atr_percent),
            volatility_regime=regime,
            confidence=0.7,
        )
