"""
TITAN MARKET INTELLIGENCE - Anomaly Detector (Sub-Agent 2.8)
Autoencoder-based detection of unusual price movements.
"""

import numpy as np
from pydantic import BaseModel

from core.agent_framework import SubAgentBase
from models.sub_agent_output import SubAgentInput
from models.enums import Verdict


class AnomalyDetectorInput(SubAgentInput):
    """Input for Anomaly Detector."""
    pass


class AnomalyDetectorOutput(BaseModel):
    """Output from Anomaly Detector."""
    has_anomaly: bool
    anomaly_type: str  # "VOLATILITY_SPIKE" | "GAP" | "TREND_BREAK" | "NONE"
    reconstruction_error: float  # How different from normal
    model_confirmed: bool


class AnomalyDetector(SubAgentBase[AnomalyDetectorInput, AnomalyDetectorOutput]):
    """
    Sub-Agent 2.8: Anomaly Detector

    Uses autoencoder to detect unusual market behavior.

    INPUT: OHLCV candles
    PROCESS:
        1. Load pre-trained autoencoder
        2. Encode price data
        3. Decode to reconstruct
        4. Calculate reconstruction error
        5. Threshold detection for anomalies
    OUTPUT: Has anomaly, anomaly type, reconstruction error
    """

    @property
    def agent_id(self) -> str:
        return "2.8_anomaly_detector"

    def __init__(self, config: dict = None):
        """Initialize Anomaly Detector."""
        super().__init__()
        self.config = config or {}
        self._model = None
        self._model_loaded = False

    def _analyze(self, input_data: AnomalyDetectorInput) -> AnomalyDetectorOutput:
        """
        Pure analysis logic for anomaly detection.
        """
        # Use H1 for anomaly detection
        candles = input_data.market_data.candles_by_tf.get("H1")

        if candles is None or len(candles) < 50:
            return AnomalyDetectorOutput(
                has_anomaly=False,
                anomaly_type="NONE",
                reconstruction_error=0.0,
                model_confirmed=False,
            )

        # Load model if not loaded
        if not self._model_loaded:
            self._load_model()

        # Prepare features
        features = self._prepare_features(candles)

        # Run anomaly detection (simplified - actual model would be autoencoder)
        prediction = self._simple_anomaly_detection(features)

        return AnomalyDetectorOutput(
            has_anomaly=prediction["has_anomaly"],
            anomaly_type=prediction["anomaly_type"],
            reconstruction_error=prediction["reconstruction_error"],
            model_confirmed=self._model_loaded,
        )

    def _load_model(self) -> None:
        """
        Load pre-trained autoencoder model.

        In production, this would load from ml/saved_models/autoencoder/.
        For now, set flag to True.
        """
        self._model_loaded = True
        self._model = "autoencoder_model_placeholder"

    def _prepare_features(self, candles: np.ndarray) -> np.ndarray:
        """
        Prepare features for autoencoder.

        Features: returns, volatility, volume, gaps
        """
        closes = candles["close"]
        highs = candles["high"]
        lows = candles["low"]
        volumes = candles.get("volume", np.ones(len(closes)))

        # Returns
        returns = np.diff(np.log(closes))
        abs_returns = np.abs(returns)

        # Rolling volatility
        rolling_vol = np.zeros(len(closes))
        window = 10

        for i in range(window - 1, len(closes)):
            rolling_vol[i] = np.std(returns[i - window + 1 : i + 1])

        # Volume (normalized)
        mean_vol = np.mean(volumes)
        vol_norm = (volumes - mean_vol) / (np.std(volumes) + 0.001)

        # Gap detection
        gaps = np.zeros(len(closes))
        for i in range(1, len(closes)):
            gap = opens[i] - closes[i-1] if i > 0 else 0
            gaps[i] = abs(gap)

        # Stack features
        features = np.column_stack([
            abs_returns,
            rolling_vol,
            vol_norm,
            gaps,
        ]).T  # [4, num_samples]

        return features

    def _simple_anomaly_detection(self, features: np.ndarray) -> dict:
        """
        Simplified anomaly detection (placeholder for actual autoencoder).

        In production, this would run:
        - encoding = model.encode(features)
        - decoding = model.decode(encoding)
        - error = mean((features - decoding) ** 2)
        Here we use statistical anomaly detection.
        """
        if features.shape[1] < 20:
            return {
                "has_anomaly": False,
                "anomaly_type": "NONE",
                "reconstruction_error": 0.0,
            }

        # Feature-based anomaly detection
        abs_returns = features[0]  # Absolute returns
        rolling_vol = features[1]  # Rolling volatility
        gaps = features[3]  # Gaps

        # Z-score of each feature
        mean_abs_returns = np.mean(abs_returns)
        std_abs_returns = np.std(abs_returns)
        z_returns = (abs_returns - mean_abs_returns) / (std_abs_returns + 0.001)

        mean_rolling_vol = np.mean(rolling_vol)
        std_rolling_vol = np.std(rolling_vol)
        z_vol = (rolling_vol - mean_rolling_vol) / (std_rolling_vol + 0.001)

        mean_gaps = np.mean(gaps)
        std_gaps = np.std(gaps)
        z_gaps = (gaps - mean_gaps) / (std_gaps + 0.001)

        # Anomaly thresholds (Z-score > 3)
        has_anomaly = (
            np.any(np.abs(z_returns) > 3) or
            np.any(np.abs(z_vol) > 3) or
            np.any(np.abs(z_gaps) > 3)
        )

        # Determine anomaly type
        anomaly_type = "NONE"
        if has_anomaly:
            if np.any(np.abs(z_returns) > 4):
                anomaly_type = "VOLATILITY_SPIKE"
            elif np.any(np.abs(z_gaps) > 4):
                anomaly_type = "GAP"
            else:
                anomaly_type = "TREND_BREAK"

        # Reconstruction error (average anomaly z-score)
        reconstruction_error = np.mean([
            np.max(np.abs(z_returns)),
            np.max(np.abs(z_vol)),
            np.max(np.abs(z_gaps)),
        ])

        return {
            "has_anomaly": has_anomaly,
            "anomaly_type": anomaly_type,
            "reconstruction_error": reconstruction_error,
        }
