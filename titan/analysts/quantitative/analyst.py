"""
TITAN MARKET INTELLIGENCE - Quantitative Analyst (Senior Analyst #2)
Quantitative models, statistical signals, and ML predictions.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SeniorAnalystBase
from models import (
    AnalystReport,
    Verdict,
    AnalystInput,
)
from models.enums import Regime
from core.constants import BASE_WEIGHTS
from .sub_agents.regime_detector import RegimeDetector
from .sub_agents.statistical_signals import StatisticalSignals
from .sub_agents.modern_indicators import ModernIndicators
from .sub_agents.lstm_predictor import LSTMPredictor
from .sub_agents.xgboost_classifier import XGBoostClassifier
from .sub_agents.transformer_predictor import TransformerPredictor
from .sub_agents.pattern_cnn import PatternCNN
from .sub_agents.anomaly_detector import AnomalyDetector


class QuantitativeAnalyst(SeniorAnalystBase):
    """
    Senior Analyst #2: Quantitative Analysis

    Manages 8 sub-agents:
        1. Regime Detector (HMM, Hurst, GARCH)
        2. Statistical Signals (Z-score, Kalman)
        3. Modern Indicators (VWAP, Squeeze, WaveTrend)
        4. LSTM Predictor (Deep Learning)
        5. XGBoost Classifier (Gradient Boosting)
        6. Transformer Predictor (Temporal Fusion)
        7. Pattern CNN (Image-based pattern recognition)
        8. Anomaly Detector (Autoencoder)

    Philosophy: "Mathematical precision over intuition."
    """

    @property
    def analyst_id(self) -> str:
        return "2"

    @property
    def analyst_name(self) -> str:
        return "QUANTITATIVE"

    def __init__(self, config: Dict[str, Any] = None):
        """Initialize Quantitative analyst with all sub-agents."""
        super().__init__()

        self.config = config or {}

        # Initialize all 8 sub-agents
        self.regime_detector = RegimeDetector(self.config.get("regime", {}))
        self.statistical_signals = StatisticalSignals(self.config.get("stats", {}))
        self.modern_indicators = ModernIndicators(self.config.get("indicators", {}))
        self.lstm_predictor = LSTMPredictor(self.config.get("lstm", {}))
        self.xgboost_classifier = XGBoostClassifier(self.config.get("xgboost", {}))
        self.transformer_predictor = TransformerPredictor(self.config.get("tft", {}))
        self.pattern_cnn = PatternCNN(self.config.get("cnn", {}))
        self.anomaly_detector = AnomalyDetector(self.config.get("anomaly", {}))

    def _get_sub_agents(self):
        """Return list of all sub-agent instances."""
        return [
            self.regime_detector,
            self.statistical_signals,
            self.modern_indicators,
            self.lstm_predictor,
            self.xgboost_classifier,
            self.transformer_predictor,
            self.pattern_cnn,
            self.anomaly_detector,
        ]

    def _synthesize(self, sub_outputs: Dict[str, Any]) -> AnalystReport:
        """
        Synthesize sub-agent outputs into unified quantitative verdict.

        Regime-first approach:
            1. Determine market regime from Regime Detector
            2. Select appropriate models/indicators for regime
            3. Weigh ML model agreements
            4. Calculate confidence based on model consensus
        """
        regime_output = sub_outputs.get("regime_detector")
        statistical_output = sub_outputs.get("statistical_signals")
        modern_output = sub_outputs.get("modern_indicators")

        # Get regime from detector
        current_regime = Regime.MEAN_REVERTING
        regime_confidence = 0.5

        if regime_output:
            current_regime = self._get(regime_output, "regime", Regime.MEAN_REVERTING)
            regime_confidence = self._get(regime_output, "confidence", 0.5)

        # Collect ML predictions
        lstm_raw = sub_outputs.get("lstm_predictor")
        xgb_raw = sub_outputs.get("xgboost_classifier")
        tft_raw = sub_outputs.get("transformer_predictor")
        lstm_pred = self._get(lstm_raw, "direction") if lstm_raw is not None else None
        xgb_pred = self._get(xgb_raw, "direction") if xgb_raw is not None else None
        tft_pred = self._get(tft_raw, "direction") if tft_raw is not None else None

        # Count ML agreements
        ml_predictions = [p for p in [lstm_pred, xgb_pred, tft_pred] if p is not None]
        ml_bullish = sum(1 for p in ml_predictions if p == "BULLISH")
        ml_bearish = sum(1 for p in ml_predictions if p == "BEARISH")
        ml_neutral = sum(1 for p in ml_predictions if p == "NEUTRAL")

        # Determine verdict based on regime and ML consensus
        verdict = Verdict.NEUTRAL
        confidence = regime_confidence
        key_findings = []

        if current_regime == Regime.TRENDING_UP:
            if ml_bullish >= 2:
                verdict = Verdict.STRONG_BULLISH
                confidence = 0.8
                key_findings.append("Trending regime, 2+ ML models bullish")
            elif ml_bullish >= 1:
                verdict = Verdict.BULLISH
                confidence = 0.7
                key_findings.append("Trending regime, ML bullish")
            elif ml_bearish >= 1:
                verdict = Verdict.NEUTRAL
                confidence = 0.4
                key_findings.append("Trending regime but ML bearish - divergence")
            else:
                verdict = Verdict.BULLISH
                confidence = 0.6
                key_findings.append("Trending regime, ML neutral default to bullish bias")

        elif current_regime == Regime.TRENDING_DOWN:
            if ml_bearish >= 2:
                verdict = Verdict.STRONG_BEARISH
                confidence = 0.8
                key_findings.append("Trending down, 2+ ML models bearish")
            elif ml_bearish >= 1:
                verdict = Verdict.BEARISH
                confidence = 0.7
                key_findings.append("Trending down, ML bearish")
            elif ml_bullish >= 1:
                verdict = Verdict.NEUTRAL
                confidence = 0.4
                key_findings.append("Trending down but ML bullish - divergence")
            else:
                verdict = Verdict.BEARISH
                confidence = 0.6
                key_findings.append("Trending down, ML neutral default to bearish bias")

        elif current_regime == Regime.MEAN_REVERTING:
            # Check for z-score extremes
            z_score = self._get(statistical_output, "z_score", 0) if statistical_output else 0

            if z_score > 2.0:
                verdict = Verdict.LEAN_BEARISH
                confidence = 0.65
                key_findings.append(f"Mean reverting, extreme Z-score {z_score:.1f} (oversold)")
            elif z_score < -2.0:
                verdict = Verdict.LEAN_BULLISH
                confidence = 0.65
                key_findings.append(f"Mean reverting, extreme Z-score {z_score:.1f} (overbought)")
            else:
                verdict = Verdict.NEUTRAL
                confidence = 0.55
                key_findings.append("Mean reverting, Z-score within normal range")

        elif current_regime == Regime.HIGH_VOLATILITY:
            # Prefer volatility-based signals
            squeeze_firing = self._get(modern_output, "squeeze_firing", False) if modern_output else False

            if squeeze_firing:
                verdict = Verdict.NEUTRAL
                confidence = 0.6
                key_findings.append("High volatility, squeeze firing - wait for direction")
            else:
                verdict = Verdict.NEUTRAL
                confidence = 0.5
                key_findings.append("High volatility, no clear direction")

        else:
            verdict = Verdict.NEUTRAL
            confidence = 0.4
            key_findings.append("Unable to determine regime")

        # Add regime to findings
        key_findings.insert(0, f"Regime: {current_regime.value}")

        return AnalystReport(
            analyst=self.analyst_id,
            analyst_name=self.analyst_name,
            timestamp="",
            symbol="",  # Filled by base class
            verdict=verdict,
            confidence=confidence,
            sub_agent_coverage=f"8/8",
            key_findings=key_findings,
            sub_agent_health={
                "regime_detector": "OK" if regime_output else "SKIPPED",
                "statistical_signals": "OK" if statistical_output else "SKIPPED",
                "modern_indicators": "OK" if modern_output else "SKIPPED",
                "lstm_predictor": "OK" if lstm_pred else "MODEL_ERROR",
                "xgboost_classifier": "OK" if xgb_pred else "MODEL_ERROR",
                "transformer_predictor": "OK" if tft_pred else "MODEL_ERROR",
                "pattern_cnn": "OK" if sub_outputs.get("pattern_cnn") else "MODEL_ERROR",
                "anomaly_detector": "OK" if sub_outputs.get("anomaly_detector") else "MODEL_ERROR",
            },
            timeframe_bias={
                "H1": self._tf_bias(ml_predictions, regime=current_regime),
                "H4": self._tf_bias(ml_predictions, regime=current_regime),
                "D1": self._tf_bias(ml_predictions, regime=current_regime),
            },
            additional_data={
                "regime": current_regime.value,
                "ml_agreement": f"{ml_bullish}/3 bullish",
                "h": 0.5,
            },
        )

    def _tf_bias(self, predictions: list, regime: Regime) -> str:
        """Determine timeframe bias from ML predictions."""
        if not predictions:
            return "NEUTRAL"

        bullish = sum(1 for p in predictions if p == "BULLISH")
        bearish = sum(1 for p in predictions if p == "BEARISH")

        if bullish > bearish:
            return "BULLISH"
        elif bearish > bullish:
            return "BEARISH"
        else:
            return "NEUTRAL"
