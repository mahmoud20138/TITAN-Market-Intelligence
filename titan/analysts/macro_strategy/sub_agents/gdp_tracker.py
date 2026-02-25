"""
TITAN MARKET INTELLIGENCE - GDP Tracker (Sub-Agent 3.5)
Tracks GDP growth momentum and economic growth trends.
"""

import logging
from typing import Dict, Any

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class GDPInput(BaseModel):
    """Input for GDP Tracker."""
    symbol: str
    base_currency: str
    quote_currency: str
    base_gdp_yoy: float = 0.0
    quote_gdp_yoy: float = 0.0


class GDPOutput(BaseModel):
    """Output from GDP Tracker."""
    momentum: str  # "ACCELERATING" | "STABLE" | "DECELERATING"
    surprise_index: float  # -1 to 1
    growth_differential: float
    recession_risk: float  # 0 to 1
    relative_strength: str  # "STRONG" | "NEUTRAL" | "WEAK"
    confidence: float = 0.5


class GDPTracker(SubAgentBase[GDPInput, GDPOutput]):
    """
    Sub-Agent 3.5: GDP Tracker

    Tracks GDP metrics:
        - YoY growth rates
        - Growth momentum
        - Relative economic strength
        - Recession risk indicators

    GDP growth is fundamental to currency strength.
    """

    @property
    def agent_id(self) -> str:
        return "3.5_gdp_tracker"

    def __init__(self, config: dict = None):
        super().__init__()
        self.config = config or {}

        # Current GDP growth rates (YoY %)
        self.gdp_rates = {
            "USD": 2.5,
            "EUR": 0.5,
            "GBP": 0.2,
            "JPY": 1.9,
            "CHF": 0.8,
            "AUD": 1.5,
            "CAD": 1.2,
            "NZD": 0.9,
        }

        # Previous quarter GDP
        self.prev_gdp_rates = {
            "USD": 2.1,
            "EUR": 0.3,
            "GBP": 0.0,
            "JPY": 1.8,
            "CHF": 0.6,
            "AUD": 1.8,
            "CAD": 1.0,
            "NZD": 1.1,
        }

        # Consensus forecasts
        self.gdp_forecasts = {
            "USD": 2.3,
            "EUR": 0.4,
            "GBP": 0.1,
            "JPY": 1.7,
            "CHF": 0.7,
            "AUD": 1.6,
            "CAD": 1.1,
            "NZD": 1.0,
        }

    def _analyze(self, input_data: GDPInput) -> GDPOutput:
        """Analyze GDP trends for currency pair."""
        base = input_data.base_currency
        quote = input_data.quote_currency

        # Get GDP rates
        base_gdp = self.gdp_rates.get(base, input_data.base_gdp_yoy or 2.0)
        quote_gdp = self.gdp_rates.get(quote, input_data.quote_gdp_yoy or 2.0)
        base_prev = self.prev_gdp_rates.get(base, base_gdp)
        quote_prev = self.prev_gdp_rates.get(quote, quote_gdp)
        base_forecast = self.gdp_forecasts.get(base, base_gdp)
        quote_forecast = self.gdp_forecasts.get(quote, quote_gdp)

        # Calculate momentum
        base_change = base_gdp - base_prev
        quote_change = quote_gdp - quote_prev

        if base_change > 0.3:
            momentum = "ACCELERATING"
        elif base_change < -0.3:
            momentum = "DECELERATING"
        else:
            momentum = "STABLE"

        # Calculate surprise index
        base_surprise = (base_gdp - base_forecast) / max(abs(base_forecast), 0.1)
        quote_surprise = (quote_gdp - quote_forecast) / max(abs(quote_forecast), 0.1)
        surprise_index = base_surprise - quote_surprise

        # Growth differential
        growth_diff = base_gdp - quote_gdp

        # Recession risk (simplified)
        recession_risk = 0.0
        if base_gdp < 0:
            recession_risk = 0.8
        elif base_gdp < 0.5:
            recession_risk = 0.5
        elif base_gdp < 1.0:
            recession_risk = 0.2

        # Relative strength
        if growth_diff > 1.0:
            relative = "STRONG"
        elif growth_diff < -1.0:
            relative = "WEAK"
        else:
            relative = "NEUTRAL"

        return GDPOutput(
            momentum=momentum,
            surprise_index=surprise_index,
            growth_differential=growth_diff,
            recession_risk=recession_risk,
            relative_strength=relative,
            confidence=0.7 if momentum != "STABLE" else 0.5,
        )
