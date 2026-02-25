"""
TITAN MARKET INTELLIGENCE - Quantitative Sub-Agents
Specialist sub-agents for quantitative analysis.
"""

from .regime_detector import RegimeDetector
from .statistical_signals import StatisticalSignals
from .modern_indicators import ModernIndicators
from .lstm_predictor import LSTMPredictor
from .xgboost_classifier import XGBoostClassifier
from .transformer_predictor import TransformerPredictor
from .pattern_cnn import PatternCNN
from .anomaly_detector import AnomalyDetector

__all__ = [
    "RegimeDetector",
    "StatisticalSignals",
    "ModernIndicators",
    "LSTMPredictor",
    "XGBoostClassifier",
    "TransformerPredictor",
    "PatternCNN",
    "AnomalyDetector",
]
