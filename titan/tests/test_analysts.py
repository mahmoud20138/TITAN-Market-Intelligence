"""
TITAN MARKET INTELLIGENCE - Analyst Tests
Tests for all senior analysts and sub-agents.
"""

import pytest
import numpy as np
from datetime import datetime

from models import Verdict, AnalystReport
from models.sub_agent_output import OBDetectorInput, OBDetectorOutput


class TestMarketStructureAnalyst:
    """Tests for Market Structure Analyst."""

    @pytest.fixture
    def analyst(self):
        from analysts.market_structure.analyst import MarketStructureAnalyst
        return MarketStructureAnalyst()

    def test_analyst_properties(self, analyst):
        """Test analyst basic properties."""
        assert analyst.analyst_id == "1"
        assert analyst.analyst_name == "MARKET_STRUCTURE"

    def test_get_sub_agents(self, analyst):
        """Test sub-agent initialization."""
        sub_agents = analyst._get_sub_agents()
        assert len(sub_agents) == 6

    def test_synthesize_bullish(self, analyst):
        """Test synthesize with bullish signals."""
        sub_outputs = {
            "order_block_detector": type('obj', (object,), {
                "bullish_obs": [type('obj', (object,), {"price_high": 1.0950, "price_low": 1.0940})()],
                "bearish_obs": [],
                "nearest_bullish": type('obj', (object,), {"price_high": 1.0950, "price_low": 1.0940})(),
                "nearest_bearish": None,
            })(),
            "fvg_detector": type('obj', (object,), {
                "open_bullish_fvgs": [type('obj', (object,), ())()],
                "open_bearish_fvgs": [],
                "nearest_unfilled_bullish": {"low": 1.0960},
                "nearest_unfilled_bearish": None,
            })(),
            "liquidity_mapper": {"sweep_status": "BULLISH_SWEEP"},
            "structure_mapper": {"structure_per_tf": {"H1": "BULLISH"}},
            "premium_discount": {"current_zone": "DISCOUNT", "range_position_pct": 25},
            "wyckoff_detector": {"phase_event": "SPRING"},
        }

        report = analyst._synthesize(sub_outputs)

        assert report.verdict in [Verdict.BULLISH, Verdict.STRONG_BULLISH]
        assert report.confidence > 0.5
        assert len(report.key_findings) > 0

    def test_synthesize_bearish(self, analyst):
        """Test synthesize with bearish signals."""
        sub_outputs = {
            "order_block_detector": type('obj', (object,), {
                "bullish_obs": [],
                "bearish_obs": [type('obj', (object,), {"price_high": 1.1050, "price_low": 1.1040})()],
                "nearest_bullish": None,
                "nearest_bearish": type('obj', (object,), {"price_high": 1.1050, "price_low": 1.1040})(),
            })(),
            "fvg_detector": type('obj', (object,), {
                "open_bullish_fvgs": [],
                "open_bearish_fvgs": [type('obj', (object,), ())()],
                "nearest_unfilled_bullish": None,
                "nearest_unfilled_bearish": {"high": 1.1040},
            })(),
            "liquidity_mapper": {"sweep_status": "BEARISH_SWEEP"},
            "structure_mapper": {"structure_per_tf": {"H1": "BEARISH"}},
            "premium_discount": {"current_zone": "PREMIUM", "range_position_pct": 85},
            "wyckoff_detector": {"phase_event": "UTAD"},
        }

        report = analyst._synthesize(sub_outputs)

        assert report.verdict in [Verdict.BEARISH, Verdict.STRONG_BEARISH]


class TestQuantitativeAnalyst:
    """Tests for Quantitative Analyst."""

    @pytest.fixture
    def analyst(self):
        from analysts.quantitative.analyst import QuantitativeAnalyst
        return QuantitativeAnalyst()

    def test_analyst_properties(self, analyst):
        """Test analyst basic properties."""
        assert analyst.analyst_id == "2"
        assert analyst.analyst_name == "QUANTITATIVE"

    def test_get_sub_agents(self, analyst):
        """Test sub-agent initialization."""
        sub_agents = analyst._get_sub_agents()
        assert len(sub_agents) == 8


class TestMacroStrategyAnalyst:
    """Tests for Macro Strategy Analyst."""

    @pytest.fixture
    def analyst(self):
        from analysts.macro_strategy.analyst import MacroStrategyAnalyst
        return MacroStrategyAnalyst()

    def test_analyst_properties(self, analyst):
        """Test analyst basic properties."""
        assert analyst.analyst_id == "3"
        assert analyst.analyst_name == "MACRO_STRATEGY"

    def test_get_sub_agents(self, analyst):
        """Test sub-agent initialization."""
        sub_agents = analyst._get_sub_agents()
        assert len(sub_agents) == 6


class TestSentimentFlowAnalyst:
    """Tests for Sentiment Flow Analyst."""

    @pytest.fixture
    def analyst(self):
        from analysts.sentiment_flow.analyst import SentimentFlowAnalyst
        return SentimentFlowAnalyst()

    def test_analyst_properties(self, analyst):
        """Test analyst basic properties."""
        assert analyst.analyst_id == "4"
        assert analyst.analyst_name == "SENTIMENT_FLOW"

    def test_contrarian_logic(self, analyst):
        """Test contrarian signal logic."""
        # Extreme retail bullish should be bearish contrarian
        sub_outputs = {
            "retail_sentiment": {"long_percentage": 85, "sentiment": "EXTREME_BULLISH"},
        }

        report = analyst._synthesize(sub_outputs)
        # Should have bearish bias due to contrarian signal
        assert report.additional_data.get("contrarian_signals", 0) >= 1


class TestAllAnalystsExist:
    """Test that all analysts can be instantiated."""

    def test_market_structure(self):
        from analysts.market_structure.analyst import MarketStructureAnalyst
        analyst = MarketStructureAnalyst()
        assert analyst is not None

    def test_quantitative(self):
        from analysts.quantitative.analyst import QuantitativeAnalyst
        analyst = QuantitativeAnalyst()
        assert analyst is not None

    def test_macro_strategy(self):
        from analysts.macro_strategy.analyst import MacroStrategyAnalyst
        analyst = MacroStrategyAnalyst()
        assert analyst is not None

    def test_sentiment_flow(self):
        from analysts.sentiment_flow.analyst import SentimentFlowAnalyst
        analyst = SentimentFlowAnalyst()
        assert analyst is not None

    def test_volatility_regime(self):
        from analysts.volatility_regime.analyst import VolatilityRegimeAnalyst
        analyst = VolatilityRegimeAnalyst()
        assert analyst is not None

    def test_sector_rotation(self):
        from analysts.sector_rotation.analyst import SectorRotationAnalyst
        analyst = SectorRotationAnalyst()
        assert analyst is not None

    def test_geopolitical(self):
        from analysts.geopolitical.analyst import GeopoliticalAnalyst
        analyst = GeopoliticalAnalyst()
        assert analyst is not None

    def test_seasonal_cycles(self):
        from analysts.seasonal_cycles.analyst import SeasonalCyclesAnalyst
        analyst = SeasonalCyclesAnalyst()
        assert analyst is not None

    def test_alternative_data(self):
        from analysts.alternative_data.analyst import AlternativeDataAnalyst
        analyst = AlternativeDataAnalyst()
        assert analyst is not None

    def test_cross_asset(self):
        from analysts.cross_asset.analyst import CrossAssetAnalyst
        analyst = CrossAssetAnalyst()
        assert analyst is not None
