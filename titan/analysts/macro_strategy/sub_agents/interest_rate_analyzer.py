"""
TITAN MARKET MARKET INTELLIGENCE - Interest Rate Analyzer (Sub-Agent 3.3)
Analyzes interest rate differentials and expectations.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class RateInput(BaseModel):
    """Input for Interest Rate Analyzer."""
    symbol: str
    base_currency: str
    quote_currency: str
    base_rate: float = 0.0
    quote_rate: float = 0.0
    base_expected_rate: float = 0.0
    quote_expected_rate: float = 0.0


class RateOutput(BaseModel):
    """Output from Interest Rate Analyzer."""
    rate_differential: float  # Current differential in %
    expected_differential: float  # Expected differential
    differential_trend: str  # "WIDENING" | "STABLE" | "NARROWING"
    carry_score: float  # -1 to 1
    rate_expectation_bias: str  # "BULLISH" | "NEUTRAL" | "BEARISH"
    next_rate_change_probability: float = 0.0
    confidence: float = 0.5


class InterestRateAnalyzer(SubAgentBase[RateInput, RateOutput]):
    """
    Sub-Agent 3.3: Interest Rate Analyzer

    Analyzes interest rate dynamics:
        - Current rate differentials
        - Expected rate changes
        - Carry trade attractiveness
        - Rate expectation bias

    Rate differential is a key driver of FX movements.
    """

    @property
    def agent_id(self) -> str:
        return "3.3_interest_rate_analyzer"

    def __init__(self, config: dict = None):
        super().__init__()
        self.config = config or {}

        # Current benchmark rates (would be updated from data feed)
        self.current_rates = {
            "USD": 5.25,
            "EUR": 4.50,
            "GBP": 5.25,
            "JPY": 0.10,
            "CHF": 1.75,
            "AUD": 4.35,
            "CAD": 5.00,
            "NZD": 5.50,
        }

        # Expected rates (based on market pricing)
        self.expected_rates = {
            "USD": 5.00,  # Expecting cuts
            "EUR": 3.75,
            "GBP": 5.00,
            "JPY": 0.25,  # Expecting hikes
            "CHF": 1.50,
            "AUD": 4.00,
            "CAD": 4.50,
            "NZD": 5.25,
        }

    def _analyze(self, input_data: RateInput) -> RateOutput:
        """Analyze interest rate differentials for currency pair."""
        base = input_data.base_currency
        quote = input_data.quote_currency

        # Get rates
        base_rate = self.current_rates.get(base, input_data.base_rate)
        quote_rate = self.current_rates.get(quote, input_data.quote_rate)
        base_expected = self.expected_rates.get(base, input_data.base_expected_rate or base_rate)
        quote_expected = self.expected_rates.get(quote, input_data.quote_expected_rate or quote_rate)

        # Calculate differentials
        current_diff = base_rate - quote_rate
        expected_diff = base_expected - quote_expected

        # Determine trend
        if expected_diff > current_diff + 0.1:
            trend = "WIDENING"
        elif expected_diff < current_diff - 0.1:
            trend = "NARROWING"
        else:
            trend = "STABLE"

        # Calculate carry score
        # Positive = long base is positive carry
        carry_score = current_diff / 5.0  # Normalize to -1 to 1
        carry_score = max(-1, min(1, carry_score))

        # Determine rate expectation bias
        if trend == "WIDENING" and current_diff > 0:
            bias = "BULLISH"
            confidence = 0.75
        elif trend == "NARROWING" and current_diff < 0:
            bias = "BULLISH"
            confidence = 0.65
        elif trend == "WIDENING" and current_diff < 0:
            bias = "BEARISH"
            confidence = 0.75
        elif trend == "NARROWING" and current_diff > 0:
            bias = "BEARISH"
            confidence = 0.65
        else:
            bias = "NEUTRAL"
            confidence = 0.5

        # Calculate probability of rate change
        base_change_prob = self._estimate_rate_change_prob(base_rate, base_expected)
        quote_change_prob = self._estimate_rate_change_prob(quote_rate, quote_expected)
        next_change_prob = max(base_change_prob, quote_change_prob)

        return RateOutput(
            rate_differential=current_diff,
            expected_differential=expected_diff,
            differential_trend=trend,
            carry_score=carry_score,
            rate_expectation_bias=bias,
            next_rate_change_probability=next_change_prob,
            confidence=confidence,
        )

    def _estimate_rate_change_prob(self, current: float, expected: float) -> float:
        """Estimate probability of rate change."""
        if abs(expected - current) < 0.1:
            return 0.1
        elif abs(expected - current) < 0.5:
            return 0.5
        else:
            return 0.8
