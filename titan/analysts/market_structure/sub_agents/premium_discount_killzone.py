"""
TITAN MARKET INTELLIGENCE - Premium/Discount & Killzone Analyzer (Sub-Agent 1.5)
Detects killzones, premium/discount areas, session timing.
"""

from typing import Optional
import numpy as np
from pydantic import BaseModel

from core.agent_framework import SubAgentBase
from models.sub_agent_output import SubAgentInput
from models.enums import Timeframe
from data.processors.common import (
    is_in_session,
    calculate_range_percentage,
)
from core.constants import (
    LONDON_OPEN_START,
    NY_OPEN_START,
)


class PremiumDiscountInput(SubAgentInput):
    """Input for Premium/Discount Analyzer."""
    pass


class PremiumDiscountOutput(BaseModel):
    """Output from Premium/Discount Analyzer."""
    current_zone: str  # "PREMIUM" | "DISCOUNT" | "KILLZONE"
    range_position_pct: float  # Current price as % of dealing range
    killzone_detected: bool  # Is price in or near killzone?
    killzone_level_high: Optional[float] = None
    killzone_level_low: Optional[float] = None
    session_bias: str  # Premium (Asian/Killzone) or Discount (London/NY)
    pd_rejection: bool  # Has price been rejected from PD?


class PremiumDiscountAnalyzer(SubAgentBase[PremiumDiscountInput, PremiumDiscountOutput]):
    """
    Sub-Agent 1.5: Premium/Discount & Killzone Analyzer

    Analyzes price location relative to daily range and session.

    INPUT: OHLCV candles (multiple timeframes)
    PROCESS:
        - Calculate daily range (high - low)
        - Determine price position in range (premium 0-80%, discount 80-100%)
        - Detect killzone patterns (double sweep of PD/HOD)
        - Identify session bias
    OUTPUT: Current zone, killzone status, session bias, PD rejection
    """

    @property
    def agent_id(self) -> str:
        return "1.5_premium_discount"

    def _analyze(self, input_data: PremiumDiscountInput) -> PremiumDiscountOutput:
        """
        Pure analysis logic for premium/discount analysis.
        """
        current_price = input_data.market_data.current_price

        # Use H4/D1 for range analysis
        d1_candles = input_data.market_data.candles_by_tf.get("D1")
        h4_candles = input_data.market_data.candles_by_tf.get("H4")

        if d1_candles is None or len(d1_candles) < 5:
            # Fallback to H4
            candles = h4_candles
            tf_str = "H4"
        else:
            candles = d1_candles
            tf_str = "D1"

        if candles is None or len(candles) == 0:
            return PremiumDiscountOutput(
                current_zone="NEUTRAL",
                range_position_pct=50.0,
                killzone_detected=False,
                session_bias="NEUTRAL",
                pd_rejection=False,
            )

        # Calculate daily range
        daily_high = np.max(candles["high"])
        daily_low = np.min(candles["low"])
        range_size = daily_high - daily_low

        # Determine price position as % of range
        range_position = calculate_range_percentage(current_price, daily_high, daily_low)

        # Determine zone
        if range_position >= 80:
            current_zone = "PREMIUM"
        elif range_position <= 20:
            current_zone = "DISCOUNT"
        else:
            current_zone = "NEUTRAL"

        # Detect killzone (double sweep of PD/LOD)
        killzone_detected = False
        killzone_level_high = None
        killzone_level_low = None

        # Check for previous day's high/low being swept
        if len(candles) >= 20:
            prev_high = np.max(candles["high"][-10:-1])
            prev_low = np.min(candles["low"][-10:-1])

            # Recent highs
            recent_highs = candles["high"][-10:]
            recent_lows = candles["low"][-10:]

            # Check if prev_high was swept (price went above then reversed)
            prev_high_swept = (
                np.any(recent_highs > prev_high * 1.001)  # 0.1% above
                and np.any(recent_lows < prev_high)
            )

            # Check if prev_low was swept
            prev_low_swept = (
                np.any(recent_lows < prev_low * 0.999)  # 0.1% below
                and np.any(recent_highs > prev_low)
            )

            # Killzone = area where both PD and LOD swept
            if prev_high_swept and prev_low_swept:
                killzone_detected = True
                killzone_level_high = prev_high
                killzone_level_low = prev_low

        # Determine session bias
        # Convert timestamps to hours for session detection
        timestamps = candles["timestamp"]
        hours = (timestamps / (1000 * 3600)) % 24

        # Asian session bias (premium)
        asian_candles = np.where(
            (hours >= 0) & (hours < 8),
            hours,
        )[0] if len(hours) > 0 else np.array([])

        # Killzone bias (Asian/Killzone)
        if asian_candles is not None and len(asian_candles) > 0:
            asian_high = np.max(candles["high"][asian_candles])
            asian_low = np.min(candles["low"][asian_candles])

            if current_price > (asian_high + asian_low) / 2:
                session_bias = "KILLZONE_BIAS"
            else:
                session_bias = "ASIAN_DISCOUNT"
        else:
            session_bias = "NEUTRAL"

        # Check for PD rejection
        pd_rejection = False
        if len(candles) >= 5:
            pd = candles["close"][0]  # Previous day close
            if pd > current_price and range_position < 50:
                pd_rejection = True

        return PremiumDiscountOutput(
            current_zone=current_zone,
            range_position_pct=range_position,
            killzone_detected=killzone_detected,
            killzone_level_high=killzone_level_high,
            killzone_level_low=killzone_level_low,
            session_bias=session_bias,
            pd_rejection=pd_rejection,
        )
