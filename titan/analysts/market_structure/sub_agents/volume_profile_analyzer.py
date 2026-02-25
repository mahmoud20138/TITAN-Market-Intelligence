"""
TITAN MARKET INTELLIGENCE - Volume Profile Analyzer (Sub-Agent 1.7)
Calculates volume profile, POC, Value Area.
"""

import numpy as np

from core.agent_framework import SubAgentBase
from models.sub_agent_output import SubAgentInput, VolumeProfileOutput
from models.enums import Timeframe
from core.constants import DEFAULT_VP_VALUE_AREA_PCT


class VolumeProfileInput(SubAgentInput):
    """Input for Volume Profile Analyzer."""
    pass


class VolumeProfileAnalyzer(SubAgentBase[VolumeProfileInput, VolumeProfileOutput]):
    """
    Sub-Agent 1.7: Volume Profile Analyzer

    Calculates volume-based price levels and auction theory.

    INPUT: OHLCV candles with volume
    PROCESS:
        - Group prices into volume buckets
        - Calculate POC (Point of Control)
        - Calculate VAH/VAL (Value Area High/Low)
        - Identify HVN/LVN (High/Low Volume Nodes)
        - Detect naked POCs (untested)
        - Determine profile shape (P/b/D/B etc.)
    OUTPUT: POC, VAH/VAL, HVNs/LVNs, profile shape, delta
    """

    @property
    def agent_id(self) -> str:
        return "1.7_volume_profile"

    def _analyze(self, input_data: VolumeProfileInput) -> VolumeProfileOutput:
        """
        Pure analysis logic for volume profile.
        """
        # Use H4 for volume profile
        candles = input_data.market_data.candles_by_tf.get("H4")

        if candles is None or len(candles) < 50:
            return VolumeProfileOutput(
                timeframe=Timeframe.H4,
                poc=0.0,
                vah=0.0,
                val=0.0,
                vah_poc_pct=0.0,
                hvns=[],
                lvns=[],
                naked_pocs=[],
                profile_shape="INSUFFICIENT_DATA",
                delta="NEUTRAL",
                delta_divergence=False,
                control_at_poc="NEUTRAL",
            )

        closes = candles["close"]
        volumes = candles.get("volume", np.ones(len(closes)))

        # Check if we have volume data
        if np.all(volumes == volumes[0]):
            # No volume data - use uniform distribution
            return VolumeProfileOutput(
                timeframe=Timeframe.H4,
                poc=closes[-1],
                vah=np.max(closes),
                val=np.min(closes),
                vah_poc_pct=50.0,
                hvns=[],
                lvns=[],
                naked_pocs=[],
                profile_shape="NEUTRAL",
                delta="NEUTRAL",
            )

        # Calculate price range for bucketing
        price_high = np.max(closes)
        price_low = np.min(closes)
        num_buckets = 50
        bucket_size = (price_high - price_low) / num_buckets

        # Create buckets
        bucket_edges = np.linspace(price_low, price_high, num_buckets + 1)
        bucket_centers = (bucket_edges[:-1] + bucket_edges[1:]) / 2

        # Allocate volume to buckets
        volume_by_bucket = np.zeros(num_buckets)

        for i in range(len(closes)):
            # Find which bucket this close falls into
            if i < len(closes):
                price = closes[i]
                vol = volumes[i]
                bucket_idx = int((price - price_low) / bucket_size)
                bucket_idx = min(bucket_idx, num_buckets - 1)
                volume_by_bucket[bucket_idx] += vol

        # Find POC (bucket with maximum volume)
        poc_idx = np.argmax(volume_by_bucket)
        poc = bucket_centers[poc_idx]
        poc_volume = volume_by_bucket[poc_idx]

        # Calculate Value Area (70% of total volume)
        total_volume = np.sum(volume_by_bucket)
        va_volume_threshold = total_volume * (DEFAULT_VP_VALUE_AREA_PCT / 100)

        cum_volume = 0
        vah_idx = poc_idx
        val_idx = poc_idx

        # Find Value Area (expand from POC)
        for i in range(poc_idx, len(volume_by_bucket)):
            cum_volume += volume_by_bucket[i]
            if cum_volume > va_volume_threshold:
                vah_idx = i
                break

        cum_volume = 0
        for i in range(poc_idx, -1, -1):
            cum_volume += volume_by_bucket[i]
            if cum_volume > va_volume_threshold:
                val_idx = i
                break

        vah = bucket_centers[vah_idx]
        val = bucket_centers[val_idx]

        # Calculate HVNs and LVNs
        avg_volume = np.mean(volume_by_bucket)
        hvn_threshold = avg_volume * 2
        lvn_threshold = avg_volume * 0.5

        hvns = []
        lvns = []

        for i in range(len(volume_by_bucket)):
            if volume_by_bucket[i] > hvn_threshold:
                hvns.append(bucket_centers[i])
            elif volume_by_bucket[i] < lvn_threshold:
                lvns.append(bucket_centers[i])

        # Determine profile shape
        poc_position = poc_idx / num_buckets
        vah_position = vah_idx / num_buckets
        val_position = val_idx / num_buckets

        if poc_position < 0.3 or poc_position > 0.7:
            # POC at extremes = P or D shape
            shape = "P" if poc_position < 0.5 else "D"
        elif vah_position < poc_position < val_position:
            # POC above VA midpoint = b shape
            shape = "b"
        elif vah_position > poc_position > val_position:
            # POC below VA midpoint = B shape
            shape = "B"
        else:
            # Balanced profile
            shape = "dP" if poc_position < 0.5 else "Pb"

        # Calculate delta (buying vs selling pressure)
        # Use OHLC to estimate delta
        buying_volume = np.where(closes > candles["open"], volumes, 0)
        selling_volume = np.where(closes < candles["open"], volumes, 0)

        total_buy = np.sum(buying_volume)
        total_sell = np.sum(selling_volume)

        if total_buy > total_sell * 1.2:
            delta = "POSITIVE"
        elif total_sell > total_buy * 1.2:
            delta = "NEGATIVE"
        else:
            delta = "NEUTRAL"

        # Check for delta divergence
        recent_buying = np.mean(buying_volume[-10:]) if len(buying_volume) >= 10 else 0
        recent_selling = np.mean(selling_volume[-10:]) if len(selling_volume) >= 10 else 0

        delta_divergence = False
        if len(buying_volume) >= 10 and len(selling_volume) >= 10:
            if delta == "POSITIVE" and recent_selling > recent_buying:
                delta_divergence = True
            elif delta == "NEGATIVE" and recent_buying > recent_selling:
                delta_divergence = True

        return VolumeProfileOutput(
            timeframe=Timeframe.H4,
            poc=poc,
            vah=vah,
            val=val,
            vah_poc_pct=DEFAULT_VP_VALUE_AREA_PCT,
            hvns=hvns,
            lvns=lvns,
            naked_pocs=[],
            profile_shape=shape,
            delta=delta,
            delta_divergence=delta_divergence,
            control_at_poc="BUYERS" if total_buy > total_sell else "SELLERS" if total_sell > total_buy else "NEUTRAL",
        )
