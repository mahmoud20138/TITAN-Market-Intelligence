"""
TITAN MARKET INTELLIGENCE - Statistical Signals (Sub-Agent 2.2)
Z-score, Kalman filter, and statistical arbitrage indicators.
"""

import numpy as np
from pydantic import BaseModel

from core.agent_framework import SubAgentBase
from models.sub_agent_output import SubAgentInput
from data.processors.common import calculate_z_score, calculate_ema
from typing import Optional


class StatisticalSignalsInput(SubAgentInput):
    """Input for Statistical Signals."""
    pass


class StatisticalSignalsOutput(BaseModel):
    """Output from Statistical Signals."""
    z_score: float  # Current z-score
    z_score_pct_rank: float  # Percentile rank (0-100)
    kalman_trend: str  # "UP" | "DOWN" | "SIDEWAYS"
    kalman_smooth: float  # Kalman filtered price
    mean_reversion_level: Optional[float] = None  # Expected reversion level
    bollinger_position: str  # "UPPER" | "MIDDLE" | "LOWER"


class StatisticalSignals(SubAgentBase[StatisticalSignalsInput, StatisticalSignalsOutput]):
    """
    Sub-Agent 2.2: Statistical Signals

    Generates statistical trading signals.

    INPUT: OHLCV candles
    PROCESS:
        1. Calculate rolling z-score (mean reversion)
        2. Kalman filter (trend following with noise reduction)
        3. Bollinger band position
        4. Mean reversion level identification
    OUTPUT: Z-score, Kalman trend, Bollinger position, reversion level
    """

    @property
    def agent_id(self) -> str:
        return "2.2_statistical_signals"

    def _analyze(self, input_data: StatisticalSignalsInput) -> StatisticalSignalsOutput:
        """
        Pure analysis logic for statistical signals.
        """
        # Use H4 for statistical analysis
        candles = input_data.market_data.candles_by_tf.get("H4")

        if candles is None or len(candles) < 30:
            return StatisticalSignalsOutput(
                z_score=0.0,
                z_score_pct_rank=50.0,
                kalman_trend="NEUTRAL",
                kalman_smooth=0.0,
                mean_reversion_level=None,
                bollinger_position="MIDDLE",
            )

        closes = candles["close"]
        current_price = closes[-1]

        # Z-score calculation (20-period)
        z_score = calculate_z_score(closes, period=20)
        z_score_pct_rank = min(100, max(0, int(50 + z_score[-1] * 25)))

        # Kalman filter (simple trend following)
        kalman_smooth, kalman_trend = self._kalman_filter(closes)

        # Bollinger band position
        bollinger_position = self._bollinger_position(closes, current_price)

        # Mean reversion level (expected pullback)
        mean_reversion_level = None
        if abs(z_score[-1]) > 2.0:
            # Extreme z-score - expect reversion to mean
            ema_20 = calculate_ema(closes, 20)
            mean_reversion_level = ema_20[-1]

        return StatisticalSignalsOutput(
            z_score=float(z_score[-1]),
            z_score_pct_rank=float(z_score_pct_rank),
            kalman_trend=kalman_trend,
            kalman_smooth=float(kalman_smooth),
            mean_reversion_level=mean_reversion_level,
            bollinger_position=bollinger_position,
        )

    def _kalman_filter(self, prices: np.ndarray) -> tuple[float, str]:
        """
        Simple Kalman filter for trend following.

        State: estimated price and trend velocity
        Process: New estimate = old estimate + Kalman gain * (measurement - old estimate)
        """
        if len(prices) < 2:
            return prices[-1], "NEUTRAL"

        # Initial estimate and covariance
        x = prices[0]
        p = 1.0  # Estimate error covariance
        q = 0.1  # Process noise covariance
        r = 1.0  # Measurement noise covariance
        k = p / (p + r)  # Kalman gain

        # Process all prices
        for price in prices[1:]:
            # Update estimate
            x = x + k * (price - x)

            # Update covariance
            p = (1 - k) * p

            # Update Kalman gain
            k = p / (p + r)

        # Determine trend direction
        if len(prices) >= 10:
            recent_prices = prices[-10:]
            if recent_prices[-1] > np.mean(recent_prices[:-1]):
                trend = "UP"
            elif recent_prices[-1] < np.mean(recent_prices[:-1]):
                trend = "DOWN"
            else:
                trend = "SIDEWAYS"
        else:
            trend = "NEUTRAL"

        return float(x), trend

    def _bollinger_position(self, prices: np.ndarray, current_price: float) -> str:
        """
        Determine price position relative to Bollinger bands.
        """
        if len(prices) < 20:
            return "MIDDLE"

        # Calculate Bollinger bands (20 period, 2 std dev)
        sma_20 = calculate_ema(prices, 20)
        std_20 = np.std(prices[-20:])

        upper_band = sma_20[-1] + 2 * std_20
        lower_band = sma_20[-1] - 2 * std_20

        if current_price > upper_band:
            return "UPPER"
        elif current_price < lower_band:
            return "LOWER"
        else:
            return "MIDDLE"
