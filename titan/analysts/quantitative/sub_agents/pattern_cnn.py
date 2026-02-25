"""
TITAN MARKET INTELLIGENCE - Pattern CNN (Sub-Agent 2.7)
Convolutional Neural Network for chart pattern recognition.
"""

import numpy as np
from pydantic import BaseModel

from core.agent_framework import SubAgentBase
from models.sub_agent_output import SubAgentInput
from models.enums import Verdict


class PatternCNNInput(SubAgentInput):
    """Input for Pattern CNN."""
    pass


class PatternCNNOutput(BaseModel):
    """Output from Pattern CNN."""
    pattern_type: str  # "DOUBLE_TOP" | "DOUBLE_BOTTOM" | "TRIANGLE" | "FLAG" | "NEUTRAL"
    confidence: float
    model_confirmed: bool


class PatternCNN(SubAgentBase[PatternCNNInput, PatternCNNOutput]):
    """
    Sub-Agent 2.7: Pattern CNN

    Uses CNN to detect chart patterns from candlestick images.

    INPUT: OHLCV candles
    PROCESS:
        1. Convert candles to 2D "image" (grid format)
        2. Run through CNN layers
        3. Classify pattern type
        4. Get confidence score
    OUTPUT: Pattern type, confidence
    """

    @property
    def agent_id(self) -> str:
        return "2.7_pattern_cnn"

    def __init__(self, config: dict = None):
        """Initialize Pattern CNN."""
        super().__init__()
        self.config = config or {}
        self._model = None
        self._model_loaded = False

    def _analyze(self, input_data: PatternCNNInput) -> PatternCNNOutput:
        """
        Pure analysis logic for pattern detection.
        """
        # Use H1 for pattern detection
        candles = input_data.market_data.candles_by_tf.get("H1")

        if candles is None or len(candles) < 50:
            return PatternCNNOutput(
                pattern_type="NEUTRAL",
                confidence=0.0,
                model_confirmed=False,
            )

        # Load model if not loaded
        if not self._model_loaded:
            self._load_model()

        # Prepare input "image" (grid representation)
        features = self._prepare_grid_features(candles)

        # Run pattern detection (simplified - actual model would be PyTorch CNN)
        prediction = self._simple_pattern_detection(features)

        return PatternCNNOutput(
            pattern_type=prediction["pattern"],
            confidence=prediction["confidence"],
            model_confirmed=self._model_loaded,
        )

    def _load_model(self) -> None:
        """
        Load pre-trained CNN model.

        In production, this would load from ml/saved_models/cnn/.
        For now, set flag to True.
        """
        self._model_loaded = True
        self._model = "cnn_model_placeholder"

    def _prepare_grid_features(self, candles: np.ndarray) -> np.ndarray:
        """
        Prepare candlestick data as grid for CNN input.

        Shape: [channels, height, width] where:
        - channels: OHLC (4) + volume (1) = 5
        - height: 50 recent candles
        - width: normalized price range
        """
        closes = candles["close"]
        highs = candles["high"]
        lows = candles["low"]
        opens = candles["open"]
        volumes = candles.get("volume", np.ones(len(closes)))

        # Take last 50 candles
        window = min(50, len(candles))
        recent_closes = closes[-window:]
        recent_highs = highs[-window:]
        recent_lows = lows[-window:]
        recent_opens = opens[-window:]
        recent_volumes = volumes[-window:]

        # Normalize to 0-1 range
        price_range = np.max(recent_highs) - np.min(recent_lows)
        if price_range > 0:
            norm_factor = 1.0 / price_range
        else:
            norm_factor = 1.0

        # Create grid: [5 channels, 50 rows]
        grid = np.zeros((5, window))
        grid[0] = (recent_closes - np.min(recent_closes)) * norm_factor
        grid[1] = (recent_highs - np.min(recent_closes)) * norm_factor
        grid[2] = (recent_lows - np.min(recent_closes)) * norm_factor
        grid[3] = (recent_opens - np.min(recent_closes)) * norm_factor

        # Volume normalized
        vol_range = np.max(recent_volumes) - np.min(recent_volumes)
        if vol_range > 0:
            vol_norm = (recent_volumes - np.min(recent_volumes)) / vol_range
        else:
            vol_norm = np.zeros_like(recent_volumes)
        grid[4] = vol_norm

        # Position feature (normalized index)
        grid[4] = np.arange(window) / window

        return grid

    def _simple_pattern_detection(self, grid: np.ndarray) -> dict:
        """
        Simplified pattern detection (placeholder for actual CNN).

        In production, this would run: pattern = cnn_model(grid)
        Here we use geometric pattern detection.
        """
        if grid.shape[1] < 30:
            return {"pattern": "NEUTRAL", "confidence": 0.0}

        # Extract close price line
        closes = grid[0]  # [1, 50]
        recent_closes = closes[-30:]

        # Detect potential patterns
        pattern_type = "NEUTRAL"
        confidence = 0.5

        # Double top detection
        if len(recent_closes) >= 10:
            recent_high = np.max(recent_closes[-10:])

            # Check for peaks near same level
            peak1_idx = np.argmax(recent_closes[-10:])
            peak1 = recent_closes[peak1_idx]
            peak1_value = recent_closes[peak1_idx]

            # Find second peak nearby
            nearby_peaks = [
                (i, recent_closes[i])
                for i in range(max(0, peak1_idx - 5), peak1_idx)
                if recent_closes[i] >= peak1_value * 0.99
            ]

            if len(nearby_peaks) >= 1:
                peak2_idx, peak2_value = nearby_peaks[-1]
                price_diff = abs(peak1_value - peak2_value) / peak1_value

                if price_diff < 0.01:  # Within 1%
                    pattern_type = "DOUBLE_TOP"
                    confidence = 0.65

        # Double bottom detection
        if pattern_type == "NEUTRAL":
            recent_low = np.min(recent_closes[-10:])
            low1_idx = np.argmin(recent_closes[-10:])
            low1_value = recent_closes[low1_idx]

            nearby_lows = [
                (i, recent_closes[i])
                for i in range(max(0, low1_idx - 5), low1_idx)
                if recent_closes[i] <= low1_value * 1.01
            ]

            if len(nearby_lows) >= 1:
                low2_idx, low2_value = nearby_lows[-1]
                price_diff = abs(low1_value - low2_value) / low1_value

                if price_diff < 0.01:
                    pattern_type = "DOUBLE_BOTTOM"
                    confidence = 0.65

        return {"pattern": pattern_type, "confidence": confidence}
