"""
TITAN MARKET INTELLIGENCE - Modern Indicators (Sub-Agent 2.3)
VWAP, TTM Squeeze, WaveTrend, and modern technical indicators.
"""

import numpy as np
from pydantic import BaseModel

from core.agent_framework import SubAgentBase
from models.sub_agent_output import SubAgentInput
from data.processors.common import calculate_ema, is_bullish_candle, is_bearish_candle
from core.constants import (
    DEFAULT_SQUEEZE_LOOKBACK,
    DEFAULT_BB_PERIOD,
    DEFAULT_BB_STD_DEV,
    DEFAULT_KC_PERIOD,
    DEFAULT_KC_ATR_MULTIPLIER,
)


class ModernIndicatorsInput(SubAgentInput):
    """Input for Modern Indicators."""
    pass


class ModernIndicatorsOutput(BaseModel):
    """Output from Modern Indicators."""
    vwap_position: str  # "ABOVE" | "BELOW" | "AT"
    squeeze_status: str  # "FIRED" | "PRE-FIRE" | "NEUTRAL"
    squeeze_direction: str  # "BULLISH" | "BEARISH"
    wave_trend: str  # "UP" | "DOWN" | "NEUTRAL"


class ModernIndicators(SubAgentBase[ModernIndicatorsInput, ModernIndicatorsOutput]):
    """
    Sub-Agent 2.3: Modern Indicators

    Generates signals from modern technical analysis.

    INPUT: OHLCV candles
    PROCESS:
        1. VWAP calculation and position
        2. TTM Squeeze detection (BB inside KC)
        3. WaveTrend (Hilbert transform-based trend)
    OUTPUT: VWAP position, squeeze status, WaveTrend
    """

    @property
    def agent_id(self) -> str:
        return "2.3_modern_indicators"

    def __init__(self, config: dict = None):
        """Initialize Modern Indicators."""
        super().__init__()
        self.config = config or {}

    def _analyze(self, input_data: ModernIndicatorsInput) -> ModernIndicatorsOutput:
        """
        Pure analysis logic for modern indicators.
        """
        # Use H1 for modern indicators
        candles = input_data.market_data.candles_by_tf.get("H1")

        if candles is None or len(candles) < 50:
            return ModernIndicatorsOutput(
                vwap_position="AT",
                squeeze_status="NEUTRAL",
                squeeze_direction="NEUTRAL",
                wave_trend="NEUTRAL",
            )

        closes = candles["close"]
        highs = candles["high"]
        lows = candles["low"]
        volumes = candles.get("volume", np.ones(len(closes)))
        current_price = closes[-1]

        # VWAP calculation
        vwap = self._calculate_vwap(closes, highs, lows, volumes)
        vwap_position = "AT"
        if current_price > vwap * 1.002:
            vwap_position = "ABOVE"
        elif current_price < vwap * 0.998:
            vwap_position = "BELOW"

        # TTM Squeeze detection
        squeeze_status, squeeze_direction = self._detect_squeeze(candles)

        # WaveTrend (simplified)
        wave_trend = self._wave_trend(closes)

        return ModernIndicatorsOutput(
            vwap_position=vwap_position,
            squeeze_status=squeeze_status,
            squeeze_direction=squeeze_direction,
            wave_trend=wave_trend,
        )

    def _calculate_vwap(
        self,
        closes: np.ndarray,
        highs: np.ndarray,
        lows: np.ndarray,
        volumes: np.ndarray,
    ) -> float:
        """Calculate Volume Weighted Average Price."""
        # Typical price
        typ_price = (highs + lows + closes) / 3

        # VWAP = cumulative(typ_price * volume) / cumulative(volume)
        cum_typ_vol = np.cumsum(typ_price * volumes)
        cum_vol = np.cumsum(volumes)

        # Avoid division by zero
        with np.errstate(divide='ignore', invalid='ignore'):
            vwap = cum_typ_vol / cum_vol

        return float(np.nan_to_num(vwap[-1]))

    def _detect_squeeze(self, candles: np.ndarray) -> tuple[str, str]:
        """
        Detect TTM Squeeze (Bollinger Bands inside Keltner Channels).
        """
        if len(candles) < DEFAULT_SQUEEZE_LOOKBACK:
            return "NEUTRAL", "NEUTRAL"

        closes = candles["close"]
        highs = candles["high"]
        lows = candles["low"]

        # Bollinger Bands
        bb_period = DEFAULT_BB_PERIOD
        bb_std = DEFAULT_BB_STD_DEV

        bb_middle = calculate_ema(closes, bb_period)

        # Rolling standard deviation
        bb_std = np.zeros(len(closes))
        for i in range(bb_period - 1, len(closes)):
            bb_std[i] = np.std(closes[i - bb_period + 1 : i + 1])

        bb_upper = bb_middle + 2 * bb_std
        bb_lower = bb_middle - 2 * bb_std

        # Keltner Channels (ATR-based)
        kc_period = DEFAULT_KC_PERIOD
        kc_mult = DEFAULT_KC_ATR_MULTIPLIER

        kc_middle = calculate_ema(closes, kc_period)

        # ATR for KC
        atr = np.zeros(len(closes))
        for i in range(kc_period, len(closes)):
            tr = highs[i] - lows[i]
            if i > 0:
                tr = max(tr, abs(highs[i] - closes[i-1]), abs(lows[i] - closes[i-1]))
            atr[i] = tr

        # Average ATR
        atr_smooth = np.zeros(len(atr))
        for i in range(kc_period - 1, len(atr)):
            atr_smooth[i] = np.mean(atr[i - kc_period + 1 : i + 1])

        kc_upper = kc_middle + kc_mult * atr_smooth
        kc_lower = kc_middle - kc_mult * atr_smooth

        # Check for squeeze (BB inside KC)
        is_squeeze = (bb_upper[-1] <= kc_upper[-1]) and (bb_lower[-1] >= kc_lower[-1])

        if not is_squeeze:
            return "NO_SQUEEZE", "NEUTRAL"

        # Determine squeeze direction based on recent candles
        recent_candles = candles[-10:]
        recent_bullish = sum(1 for i in range(len(recent_candles))
                                if is_bullish_candle(recent_candles["open"][i:i+1],
                                                  recent_candles["close"][i:i+1]))
        recent_bearish = len(recent_candles) - recent_bullish

        squeeze_direction = "NEUTRAL"
        if recent_bullish > recent_bearish * 1.5:
            squeeze_direction = "BULLISH"
        elif recent_bearish > recent_bullish * 1.5:
            squeeze_direction = "BEARISH"

        return "FIRED", squeeze_direction

    def _wave_trend(self, prices: np.ndarray) -> str:
        """
        Simplified WaveTrend (trend following).
        """
        if len(prices) < 20:
            return "NEUTRAL"

        # Use EMA crossover
        ema_10 = calculate_ema(prices, 10)
        ema_20 = calculate_ema(prices, 20)

        current_ema10 = ema_10[-1]
        current_ema20 = ema_20[-1]

        if current_ema10 > current_ema20:
            return "UP"
        elif current_ema10 < current_ema20:
            return "DOWN"
        else:
            return "NEUTRAL"
