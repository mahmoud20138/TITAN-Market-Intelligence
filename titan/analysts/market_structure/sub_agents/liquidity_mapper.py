"""
TITAN MARKET INTELLIGENCE - Liquidity Mapper (Sub-Agent 1.3)
Detects Buy-Side Liquidity (BSL) and Sell-Side Liquidity (SSL) levels.
"""

import numpy as np

from core.agent_framework import SubAgentBase
from models.sub_agent_output import (
    LiquidityMapperInput,
    LiquidityMapperOutput,
    LiquidityLevel,
    SwingPoint,
)
from models.enums import Timeframe
from data.processors.common import (
    find_swing_highs,
    find_swing_lows,
    is_in_session,
)
from core.constants import (
    DEFAULT_SWING_LEFT_BARS,
    DEFAULT_SWING_RIGHT_BARS,
    ASIAN_SESSION_START,
    ASIAN_SESSION_END,
    LONDON_OPEN_START,
    LONDON_OPEN_END,
    NY_OPEN_START,
    NY_OPEN_END,
)


class LiquidityMapper(SubAgentBase[LiquidityMapperInput, LiquidityMapperOutput]):
    """
    Sub-Agent 1.3: Liquidity Mapper

    Detects institutional liquidity levels (BSL/SSL) for stop hunting.

    INPUT: OHLCV candles, swing points
    PROCESS:
        - Identify equal highs (BSL) and equal lows (SSL)
        - Track sweep events (price visits level then reverses)
        - Identify session-specific liquidity
        - Map liquidity voids (areas with no liquidity)
    OUTPUT: BSL/SSL levels, sweep history, next targets
    """

    @property
    def agent_id(self) -> str:
        return "1.3_liquidity_mapper"

    def __init__(self, config: dict = None):
        """Initialize Liquidity Mapper."""
        super().__init__()

        self.config = config or {}
        self.equal_tolerance_pips = self.config.get("equal_tolerance_pips", 5.0)

    def _analyze(self, input_data: LiquidityMapperInput) -> LiquidityMapperOutput:
        """
        Pure analysis logic for liquidity mapping.
        """
        bsl_levels = []
        ssl_levels = []
        equal_highs = []
        equal_lows = []
        recent_sweeps = []
        liquidity_voids = []

        # Process each timeframe
        for tf_str, candles in input_data.candles_by_tf.items():
            if len(candles) < 5:
                continue

            # Convert timestamps to hours for session detection
            hours = (candles["timestamp"] / (1000 * 3600)) % 24

            # Find equal highs (BSL)
            for i in range(len(candles)):
                # Check for equal high within tolerance
                for j in range(i + 1, min(i + 20, len(candles))):
                    if abs(candles["high"][i] - candles["high"][j]) <= self.equal_tolerance_pips * 0.0001:
                        # Found equal high level
                        if i not in equal_highs:
                            bsl_levels.append(
                                LiquidityLevel(
                                    timeframe=Timeframe(tf_str),
                                    level_type="BSL",
                                    price=candles["high"][i],
                                    is_equal=True,
                                    session=self._get_session(hours[i]),
                                    age_candles=len(candles) - i,
                                )
                            )
                            equal_highs.extend([i, j])

            # Find equal lows (SSL)
            for i in range(len(candles)):
                for j in range(i + 1, min(i + 20, len(candles))):
                    if abs(candles["low"][i] - candles["low"][j]) <= self.equal_tolerance_pips * 0.0001:
                        if i not in equal_lows:
                            ssl_levels.append(
                                LiquidityLevel(
                                    timeframe=Timeframe(tf_str),
                                    level_type="SSL",
                                    price=candles["low"][i],
                                    is_equal=True,
                                    session=self._get_session(hours[i]),
                                    age_candles=len(candles) - i,
                                )
                            )
                            equal_lows.extend([i, j])

            # Detect sweeps (price sweeps through BSL/SSL then reverses)
            for i in range(2, len(candles) - 2):
                # Check for BSL sweep
                if len(candles["high"]) > i + 2:
                    # Check if price swept through recent high
                    recent_high = np.max(candles["high"][:i])
                    current_high = candles["high"][i]
                    if current_high > recent_high and i not in equal_highs:
                        # Not a sweep, just new high
                        continue

                    # Price came back down after touching high
                    if (
                        candles["low"][i+1] < recent_high
                        and candles["high"][i] == recent_high
                    ):
                        recent_sweeps.append({
                            "type": "BSL_SWEEP",
                            "price": recent_high,
                            "timeframe": Timeframe(tf_str),
                            "index": i,
                        })
                        # Create liquidity void
                        liquidity_voids.append({
                            "type": "BSL_VOID",
                            "price_high": recent_high,
                            "price_low": np.min(candles["low"][i:i+10]),
                            "timeframe": Timeframe(tf_str),
                        })

                # Check for SSL sweep
                if len(candles["low"]) > i + 2:
                    recent_low = np.min(candles["low"][:i])
                    current_low = candles["low"][i]

                    if current_low < recent_low and i not in equal_lows:
                        continue

                    if (
                        candles["high"][i+1] > recent_low
                        and candles["low"][i] == recent_low
                    ):
                        recent_sweeps.append({
                            "type": "SSL_SWEEP",
                            "price": recent_low,
                            "timeframe": Timeframe(tf_str),
                            "index": i,
                        })
                        liquidity_voids.append({
                            "type": "SSL_VOID",
                            "price_low": recent_low,
                            "price_high": np.max(candles["high"][i:i+10]),
                            "timeframe": Timeframe(tf_str),
                        })

        # Determine sweep status
        if recent_sweeps:
            last_sweep = recent_sweeps[-1]
            sweep_status = f"{last_sweep['type']} at {last_sweep['price']}"

            # Determine next likely target
            if last_sweep["type"] == "BSL_SWEEP":
                next_target = {
                    "type": "SSL",
                    "reason": "After BSL sweep, likely test SSL",
                    "price": min([l.price for l in ssl_levels]) if ssl_levels else None,
                }
            else:
                next_target = {
                    "type": "BSL",
                    "reason": "After SSL sweep, likely test BSL",
                    "price": max([l.price for l in bsl_levels]) if bsl_levels else None,
                }
        else:
            sweep_status = "NO_SWEEP_RECENT"
            next_target = None

        return LiquidityMapperOutput(
            bsl_levels=[lv.price for lv in bsl_levels],
            ssl_levels=[lv.price for lv in ssl_levels],
            equal_highs=[candles["high"][i] for candles in input_data.candles_by_tf.values() for i in range(len(candles["high"]))],
            equal_lows=[candles["low"][i] for candles in input_data.candles_by_tf.values() for i in range(len(candles["low"]))],
            recent_sweeps=recent_sweeps,
            next_likely_target=next_target,
            liquidity_voids=liquidity_voids,
            sweep_status=sweep_status,
        )

    def _get_session(self, hour: float) -> str:
        """Determine trading session from hour (UTC)."""
        if ASIAN_SESSION_START <= hour < ASIAN_SESSION_END:
            return "ASIAN"
        elif LONDON_OPEN_START <= hour < LONDON_OPEN_END:
            return "LONDON"
        elif NY_OPEN_START <= hour < NY_OPEN_END:
            return "NY"
        else:
            return "OFF_SESSION"
