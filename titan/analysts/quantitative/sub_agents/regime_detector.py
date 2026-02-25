"""
TITAN MARKET INTELLIGENCE - Regime Detector (Sub-Agent 2.1)
Detects market regime using HMM, Hurst exponent, GARCH.
"""

import numpy as np
from pydantic import BaseModel

from core.agent_framework import SubAgentBase
from models.sub_agent_output import SubAgentInput
from models.enums import Regime


class RegimeDetectorInput(SubAgentInput):
    """Input for Regime Detector."""
    pass


class RegimeDetectorOutput(BaseModel):
    """Output from Regime Detector."""
    regime: Regime
    confidence: float
    hurst_exponent: float
    volatility_state: str  # "LOW" | "NORMAL" | "HIGH"
    garch_persistence: float


class RegimeDetector(SubAgentBase[RegimeDetectorInput, RegimeDetectorOutput]):
    """
    Sub-Agent 2.1: Regime Detector

    Classifies market state using multiple methods.

    INPUT: OHLCV candles
    PROCESS:
        1. Calculate Hurst exponent (measure of trend strength)
        2. Detect volatility clustering (GARCH-like)
        3. Classify into: TRENDING/MEAN_REVERTING/RANDOM_WALK/HIGH_VOLATILITY/COMPRESSION
    OUTPUT: Current regime, confidence, supporting metrics
    """

    @property
    def agent_id(self) -> str:
        return "2.1_regime_detector"

    def _analyze(self, input_data: RegimeDetectorInput) -> RegimeDetectorOutput:
        """
        Pure analysis logic for regime detection.
        """
        # Use H4/D1 for regime analysis
        d1_candles = input_data.market_data.candles_by_tf.get("D1")
        h4_candles = input_data.market_data.candles_by_tf.get("H4")

        candles = d1_candles if d1_candles is not None else h4_candles

        if candles is None or len(candles) < 100:
            return RegimeDetectorOutput(
                regime=Regime.RANDOM_WALK,
                confidence=0.3,
                hurst_exponent=0.5,
                volatility_state="UNKNOWN",
                garch_persistence=0.0,
            )

        closes = candles["close"]
        highs = candles["high"]
        lows = candles["low"]

        # Calculate Hurst exponent
        hurst = self._calculate_hurst(closes)

        # Calculate rolling volatility
        returns = np.diff(np.log(closes))
        rolling_vol = np.zeros(len(closes))
        window = 20

        for i in range(window, len(closes)):
            window_returns = returns[i-window:i]
            vol = np.std(window_returns)
            rolling_vol[i] = vol

        # Volatility state classification
        avg_vol = np.mean(rolling_vol[window:])
        current_vol = rolling_vol[-1]

        if current_vol < avg_vol * 0.6:
            vol_state = "LOW"
        elif current_vol > avg_vol * 1.5:
            vol_state = "HIGH"
        else:
            vol_state = "NORMAL"

        # GARCH-like persistence (does volatility cluster?)
        vol_changes = np.diff(rolling_vol[window:])
        persistence = np.mean(np.abs(vol_changes)) / np.mean(rolling_vol[window:])

        # Determine regime based on Hurst and volatility
        if hurst > 0.6:
            # Strong trend
            if vol_state == "LOW":
                regime = Regime.TRENDING_UP
                confidence = 0.8
            elif vol_state == "NORMAL":
                regime = Regime.TRENDING_UP
                confidence = 0.75
            else:
                regime = Regime.HIGH_VOLATILITY
                confidence = 0.7
        elif hurst < 0.4:
            # Strong mean reversion
            if vol_state == "LOW":
                regime = Regime.MEAN_REVERTING
                confidence = 0.8
            elif vol_state == "NORMAL":
                regime = Regime.MEAN_REVERTING
                confidence = 0.75
            else:
                regime = Regime.HIGH_VOLATILITY
                confidence = 0.7
        else:
            # Random walk / compression
            if vol_state == "LOW":
                regime = Regime.COMPRESSION
                confidence = 0.65
            else:
                regime = Regime.RANDOM_WALK
                confidence = 0.5

        return RegimeDetectorOutput(
            regime=regime,
            confidence=confidence,
            hurst_exponent=hurst,
            volatility_state=vol_state,
            garch_persistence=persistence,
        )

    def _calculate_hurst(self, series: np.ndarray, max_lag: int = 20) -> float:
        """
        Calculate Hurst exponent using R/S analysis.

        H = 0.5 (random walk), H = 1 (trending), H = 0 (mean reverting)
        """
        if len(series) < 50:
            return 0.5

        n = len(series)
        log_series = np.log(series)

        # Calculate R/S for different lags
        rs_values = []

        for lag in range(10, min(max_lag, n // 10)):
            k = int(np.floor(n / lag))

            # Calculate R/S ranges
            ranges = []
            for i in range(k):
                segment = log_series[i * lag : (i + 1) * lag]
                r_range = np.max(segment) - np.min(segment)
                ranges.append(r_range)

            # Calculate average R/S
            avg_range = np.mean(ranges)

            # Calculate log-log slope
            x = np.log(np.arange(10, k + 1))
            y = np.log(ranges)

            if len(y) >= 2:
                # Linear regression
                slope = (len(y) * np.sum(x * y) - np.sum(x) * np.sum(y)) / (len(y) * np.sum(x * x) - np.sum(x) ** 2)
            else:
                slope = 0

            rs_values.append(avg_range)

            # H = 2 * slope (Hurst exponent estimate)
            if len(rs_values) >= 2:
                # Average of H values
                h_avg = 2 * np.mean([
                    np.log(rs_values[i+1]) - np.log(rs_values[i])
                    for i in range(len(rs_values) - 1)
                ])
                rs_values.append(h_avg)

        # Average Hurst estimate
        hurst = np.mean(rs_values) if rs_values else 0.5

        return np.clip(hurst, 0.0, 1.0)
