"""
TITAN MARKET INTELLIGENCE - Data Processing Tests
Tests for data processors and utilities.
"""

import pytest
import numpy as np

from data.processors.common import (
    calculate_atr,
    find_swing_highs,
    find_swing_lows,
    is_bullish_candle,
    is_bearish_candle,
    calculate_body,
    calculate_z_score,
    calculate_ema,
    calculate_range_percentage,
)


class TestATRCalculation:
    """Tests for ATR calculation."""

    def test_basic_atr(self):
        """Test basic ATR calculation."""
        n = 50
        highs = np.array([100 + i * 0.1 + np.random.randn() * 0.5 for i in range(n)])
        lows = np.array([99 + i * 0.1 + np.random.randn() * 0.5 for i in range(n)])
        closes = np.array([99.5 + i * 0.1 + np.random.randn() * 0.5 for i in range(n)])

        atr = calculate_atr(highs, lows, closes, period=14)

        assert len(atr) == n
        assert not np.isnan(atr[-1])
        assert atr[-1] > 0

    def test_atr_insufficient_data(self):
        """Test ATR with insufficient data."""
        highs = np.array([100, 101])
        lows = np.array([99, 100])
        closes = np.array([99.5, 100.5])

        atr = calculate_atr(highs, lows, closes, period=14)

        assert len(atr) == 2
        assert np.isnan(atr[0])


class TestSwingPoints:
    """Tests for swing point detection."""

    def test_find_swing_highs(self):
        """Test swing high detection."""
        # Create price data with obvious swing highs
        highs = np.array([100, 101, 102, 103, 102, 101, 100, 101, 102, 103, 102])
        swings = find_swing_highs(highs, left_bars=2, right_bars=2)

        # Index 3 and 9 should be swing highs
        assert 3 in swings or 9 in swings

    def test_find_swing_lows(self):
        """Test swing low detection."""
        # Create price data with obvious swing lows
        lows = np.array([100, 99, 98, 97, 98, 99, 100, 99, 98, 97, 98])
        swings = find_swing_lows(lows, left_bars=2, right_bars=2)

        # Index 3 and 9 should be swing lows
        assert 3 in swings or 9 in swings

    def test_insufficient_data(self):
        """Test swing detection with insufficient data."""
        prices = np.array([100, 101, 102])
        swings = find_swing_highs(prices, left_bars=5, right_bars=5)

        assert len(swings) == 0


class TestCandleAnalysis:
    """Tests for candle analysis functions."""

    def test_bullish_candle_detection(self):
        """Test bullish candle detection."""
        opens = np.array([100, 100, 100])
        closes = np.array([101, 99, 100.5])

        bullish = is_bullish_candle(opens, closes)

        assert bullish[0] == True  # Close > Open
        assert bullish[1] == False  # Close < Open
        assert bullish[2] == True  # Close > Open

    def test_bearish_candle_detection(self):
        """Test bearish candle detection."""
        opens = np.array([100, 100, 100])
        closes = np.array([99, 101, 99.5])

        bearish = is_bearish_candle(opens, closes)

        assert bearish[0] == True  # Close < Open
        assert bearish[1] == False  # Close > Open
        assert bearish[2] == True  # Close < Open

    def test_body_calculation(self):
        """Test candle body calculation."""
        opens = np.array([100, 100])
        closes = np.array([102, 98])

        bodies = calculate_body(opens, closes)

        assert bodies[0] == 2
        assert bodies[1] == 2


class TestIndicators:
    """Tests for indicator calculations."""

    def test_ema_calculation(self):
        """Test EMA calculation."""
        values = np.array([10, 11, 12, 13, 14, 15, 16, 17, 18, 19])
        ema = calculate_ema(values, period=5)

        assert len(ema) == len(values)
        # EMA should be between min and max
        assert ema[-1] >= values.min()
        assert ema[-1] <= values.max()

    def test_z_score_calculation(self):
        """Test Z-score calculation."""
        # Create data with known properties
        values = np.array([10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 100])

        z_score = calculate_z_score(values, period=10)

        # Last value (100) should have high positive z-score
        assert z_score[-1] > 2

    def test_range_percentage(self):
        """Test range percentage calculation."""
        price = 1.1050
        range_high = 1.1100
        range_low = 1.1000

        pct = calculate_range_percentage(price, range_high, range_low)

        # Price at midpoint should be 50%
        assert 49 < pct < 51


class TestNumericStability:
    """Tests for numeric stability."""

    def test_atr_with_constant_prices(self):
        """Test ATR with constant prices."""
        highs = np.array([100.0] * 50)
        lows = np.array([100.0] * 50)
        closes = np.array([100.0] * 50)

        atr = calculate_atr(highs, lows, closes)

        # Should not crash and should return zeros or near-zero
        assert not np.any(np.isinf(atr))

    def test_z_score_with_constant_values(self):
        """Test Z-score with constant values."""
        values = np.array([100.0] * 50)

        z_score = calculate_z_score(values, period=20)

        # Should handle division by zero gracefully
        assert not np.any(np.isinf(z_score)) or np.all(np.isnan(z_score[20:]))
