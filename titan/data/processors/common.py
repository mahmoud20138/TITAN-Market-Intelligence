"""
TITAN MARKET INTELLIGENCE - Common Analysis Utilities
Shared functions used by many sub-agents (DRY principle).
"""

import numpy as np
from typing import Tuple, Optional

from core.constants import DEFAULT_ATR_PERIOD, DEFAULT_SWING_LEFT_BARS, DEFAULT_SWING_RIGHT_BARS


def calculate_atr(
    highs: np.ndarray,
    lows: np.ndarray,
    closes: np.ndarray,
    period: int = DEFAULT_ATR_PERIOD,
) -> np.ndarray:
    """
    Average True Range - volatility measure.

    Used by: almost every sub-agent.

    EMA-based ATR (like MT5 uses):
        tr[0] = high[0] - low[0]
        tr[i] = max(high[i] - low[i], abs(high[i] - close[i-1]), abs(low[i] - close[i-1]))
        atr[i] = EMA(atr)
    """
    if len(highs) != len(lows) or len(lows) != len(closes):
        raise ValueError("Input arrays must have same length")

    if len(closes) < period:
        # Return array of NaNs if insufficient data
        return np.full(len(closes), np.nan)

    # Calculate True Range
    tr = np.zeros(len(closes), dtype=np.float64)
    tr[0] = highs[0] - lows[0]

    for i in range(1, len(closes)):
        hl_range = highs[i] - lows[i]
        hc_diff = abs(highs[i] - closes[i-1])
        lc_diff = abs(lows[i] - closes[i-1])
        tr[i] = max(hl_range, hc_diff, lc_diff)

    # EMA smoothing (same multiplier as MT5: 2/(period+1))
    multiplier = 2 / (period + 1)

    atr = np.zeros(len(closes), dtype=np.float64)
    atr[period - 1] = np.mean(tr[:period])  # Initial ATR = mean of first period

    for i in range(period, len(closes)):
        atr[i] = tr[i] * multiplier + atr[i-1] * (1 - multiplier)

    return atr


def find_swing_highs(
    highs: np.ndarray,
    left_bars: int = DEFAULT_SWING_LEFT_BARS,
    right_bars: int = DEFAULT_SWING_RIGHT_BARS,
) -> np.ndarray:
    """
    Find swing highs in price data.

    Used by: OrderBlockDetector, LiquidityMapper, StructureMapper,
             WyckoffDetector, PremiumDiscountAnalyzer.

    Returns array of indices where swing highs occur.
    """
    if len(highs) < left_bars + right_bars + 1:
        return np.array([])

    swings = np.zeros(len(highs), dtype=bool)

    for i in range(left_bars, len(highs) - right_bars):
        # Check if this is the highest in window
        window_highs = highs[i - left_bars : i + right_bars + 1]
        if highs[i] == np.max(window_highs):
            swings[i] = True

    return np.where(swings)[0]


def find_swing_lows(
    lows: np.ndarray,
    left_bars: int = DEFAULT_SWING_LEFT_BARS,
    right_bars: int = DEFAULT_SWING_RIGHT_BARS,
) -> np.ndarray:
    """
    Find swing lows in price data.

    Used by: OrderBlockDetector, LiquidityMapper, StructureMapper,
             WyckoffDetector, PremiumDiscountAnalyzer.

    Returns array of indices where swing lows occur.
    """
    if len(lows) < left_bars + right_bars + 1:
        return np.array([])

    swings = np.zeros(len(lows), dtype=bool)

    for i in range(left_bars, len(lows) - right_bars):
        window_lows = lows[i - left_bars : i + right_bars + 1]
        if lows[i] == np.min(window_lows):
            swings[i] = True

    return np.where(swings)[0]


def is_bullish_candle(open_prices: np.ndarray, close_prices: np.ndarray) -> np.ndarray:
    """
    Identify bullish candles.

    Used by: Almost all sub-agents.

    Returns boolean array where True = bullish (close > open).
    """
    return close_prices > open_prices


def is_bearish_candle(open_prices: np.ndarray, close_prices: np.ndarray) -> np.ndarray:
    """
    Identify bearish candles.

    Used by: Almost all sub-agents.

    Returns boolean array where True = bearish (close < open).
    """
    return close_prices < open_prices


def calculate_body(open_prices: np.ndarray, close_prices: np.ndarray) -> np.ndarray:
    """
    Calculate candle body sizes.

    Used by: OrderBlockDetector, FVGDetector, WyckoffDetector.
    """
    return np.abs(close_prices - open_prices)


def calculate_wick_ratio(
    highs: np.ndarray,
    lows: np.ndarray,
    opens: np.ndarray,
    closes: np.ndarray,
) -> np.ndarray:
    """
    Calculate wick ratio (upper wick / body or lower wick / body).

    Used by: OrderBlockDetector for refinement.

    Returns the ratio of larger wick to body.
    """
    bodies = calculate_body(opens, closes)
    upper_wicks = highs - np.maximum(opens, closes)
    lower_wicks = np.minimum(opens, closes) - lows
    max_wicks = np.maximum(upper_wicks, lower_wicks)

    # Avoid division by zero
    with np.errstate(divide='ignore', invalid='ignore'):
        ratio = np.where(bodies > 0, max_wicks / bodies, 0)

    return np.nan_to_num(ratio)


def detect_displacement(
    candles: np.ndarray,
    atr: np.ndarray,
    min_displacement_atr: float = 1.5,
    min_bars: int = 3,
) -> np.ndarray:
    """
    Detect price displacement moves.

    Used by: OrderBlockDetector, FVGDetector, PremiumDiscountAnalyzer.

    Returns boolean array where True = bar is part of displacement.
    """
    if len(candles) == 0 or len(atr) == 0:
        return np.array([])

    # Large body candles
    bodies = calculate_body(candles["open"], candles["close"])

    # Use rolling ATR for dynamic threshold
    displacement_threshold = atr * min_displacement_atr

    large_body = bodies > displacement_threshold

    # Find consecutive large body candles in same direction
    bullish = is_bullish_candle(candles["open"], candles["close"])
    bearish = is_bearish_candle(candles["open"], candles["close"])

    # Initialize displacement array
    displacement = np.zeros(len(candles), dtype=bool)

    for i in range(len(candles)):
        if not large_body[i]:
            continue

        # Count consecutive large body bars in same direction
        if bullish[i]:
            count = 0
            for j in range(max(0, i - min_bars), i):
                if bullish[j] and large_body[j]:
                    count += 1
                else:
                    break

            displacement[i] = count >= min_bars

        elif bearish[i]:
            count = 0
            for j in range(max(0, i - min_bars), i):
                if bearish[j] and large_body[j]:
                    count += 1
                else:
                    break

            displacement[i] = count >= min_bars

    return displacement


def find_equal_highs(
    highs: np.ndarray,
    tolerance_pips: float = 5.0,
    pip_value: float = 0.0001,
) -> np.ndarray:
    """
    Find equal high levels (within tolerance).

    Used by: LiquidityMapper.

    Returns array of indices where equal highs occur.
    """
    tolerance = tolerance_pips * pip_value

    equal_indices = np.zeros(len(highs), dtype=bool)

    for i in range(len(highs)):
        for j in range(i + 1, min(i + 20, len(highs))):
            # Check if within tolerance
            if abs(highs[i] - highs[j]) <= tolerance:
                # Both points are part of equal high level
                equal_indices[i] = True
                equal_indices[j] = True
                break  # Found a match for i

    return np.where(equal_indices)[0]


def find_equal_lows(
    lows: np.ndarray,
    tolerance_pips: float = 5.0,
    pip_value: float = 0.0001,
) -> np.ndarray:
    """
    Find equal low levels (within tolerance).

    Used by: LiquidityMapper.

    Returns array of indices where equal lows occur.
    """
    tolerance = tolerance_pips * pip_value

    equal_indices = np.zeros(len(lows), dtype=bool)

    for i in range(len(lows)):
        for j in range(i + 1, min(i + 20, len(lows))):
            if abs(lows[i] - lows[j]) <= tolerance:
                equal_indices[i] = True
                equal_indices[j] = True
                break

    return np.where(equal_indices)[0]


def is_in_session(
    timestamps_ms: np.ndarray,
    session_start_hour: int,
    session_end_hour: int,
) -> np.ndarray:
    """
    Identify bars within a trading session (UTC hours).

    Used by: PremiumDiscountAnalyzer, Session analysis.

    Returns boolean array where True = in session.
    """
    if len(timestamps_ms) == 0:
        return np.array([])

    hours = (timestamps_ms / (1000 * 3600)) % 24

    # Handle session crossing midnight
    if session_start_hour < session_end_hour:
        in_session = (hours >= session_start_hour) & (hours < session_end_hour)
    else:
        in_session = (hours >= session_start_hour) | (hours < session_end_hour)

    return in_session


def calculate_range_percentage(
    price: float,
    range_high: float,
    range_low: float,
) -> float:
    """
    Calculate price position as percentage of dealing range.

    Used by: PremiumDiscountAnalyzer.

    0% = range low, 50% = equilibrium, 100% = range high.
    """
    if range_high == range_low:
        return 50.0

    range_size = range_high - range_low
    position = (price - range_low) / range_size

    return min(100.0, max(0.0, position * 100))


def calculate_ema(
    values: np.ndarray,
    period: int,
) -> np.ndarray:
    """
    Calculate Exponential Moving Average.

    Used by: ATR, modern indicators.
    """
    if len(values) == 0:
        return np.array([])

    multiplier = 2 / (period + 1)
    ema = np.zeros(len(values), dtype=np.float64)

    # Initial value = SMA of first period
    ema[period - 1] = np.mean(values[:period]) if len(values) >= period else values[0]

    for i in range(period, len(values)):
        ema[i] = (values[i] - ema[i-1]) * multiplier + ema[i-1]

    return ema


def calculate_z_score(
    values: np.ndarray,
    period: int = 20,
) -> np.ndarray:
    """
    Calculate rolling Z-score for mean reversion.

    Used by: Quantitative analyst, volatility analyst.

    Returns values normalized to standard deviations from mean.
    """
    if len(values) < period:
        return np.full(len(values), np.nan)

    # Rolling mean
    mean = np.zeros(len(values))
    for i in range(period - 1, len(values)):
        mean[i] = np.mean(values[max(0, i - period + 1) : i + 1])

    # Rolling std
    std = np.zeros(len(values))
    for i in range(period - 1, len(values)):
        window = values[max(0, i - period + 1) : i + 1]
        std[i] = np.std(window) if len(window) > 1 else 0

    # Z-score: (value - mean) / std
    with np.errstate(divide='ignore', invalid='ignore'):
        z_score = (values - mean) / std

    return z_score
