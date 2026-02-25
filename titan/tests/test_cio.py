"""
TITAN MARKET INTELLIGENCE - CIO Tests
Tests for Chief Intelligence Officer.
"""

import pytest
from datetime import datetime, timezone

from core.cio import CIO
from models import Verdict, AnalystReport


class TestCIOConsensus:
    """Tests for CIO consensus calculation."""

    @pytest.fixture
    def cio(self):
        from analysts.market_structure.analyst import MarketStructureAnalyst
        from analysts.quantitative.analyst import QuantitativeAnalyst

        analysts = {
            "market_structure": MarketStructureAnalyst(),
            "quantitative": QuantitativeAnalyst(),
        }
        return CIO(analysts)

    def test_score_to_verdict(self, cio):
        """Test score to verdict conversion."""
        assert cio._score_to_verdict(1.5) == Verdict.STRONG_BULLISH
        assert cio._score_to_verdict(0.8) == Verdict.BULLISH
        assert cio._score_to_verdict(0.4) == Verdict.LEAN_BULLISH
        assert cio._score_to_verdict(0.0) == Verdict.NEUTRAL
        assert cio._score_to_verdict(-0.4) == Verdict.LEAN_BEARISH
        assert cio._score_to_verdict(-0.8) == Verdict.BEARISH
        assert cio._score_to_verdict(-1.5) == Verdict.STRONG_BEARISH

    def test_score_to_magnitude(self, cio):
        """Test score to magnitude conversion."""
        assert cio._score_to_magnitude(1.5) == "EXTREME"
        assert cio._score_to_magnitude(0.8) == "SIGNIFICANT"
        assert cio._score_to_magnitude(0.4) == "MODERATE"
        assert cio._score_to_magnitude(0.1) == "MINIMAL"

    def test_calculate_consensus_unanimous(self, cio):
        """Test consensus with unanimous agreement."""
        reports = {
            "market_structure": AnalystReport(
                analyst="1",
                analyst_name="MARKET_STRUCTURE",
                timestamp="",
                symbol="EURUSD",
                verdict=Verdict.BULLISH,
                confidence=0.8,
                sub_agent_coverage="6/6",
            ),
            "quantitative": AnalystReport(
                analyst="2",
                analyst_name="QUANTITATIVE",
                timestamp="",
                symbol="EURUSD",
                verdict=Verdict.BULLISH,
                confidence=0.7,
                sub_agent_coverage="8/8",
            ),
        }

        weights = {"market_structure": 0.18, "quantitative": 0.14}
        result = cio._calculate_consensus(reports, weights)

        assert result["bullish_votes"] == 2
        assert result["bearish_votes"] == 0
        assert result["score"] > 0
        assert result["distribution_type"] == "UNIMODAL_CONSENSUS"

    def test_calculate_consensus_mixed(self, cio):
        """Test consensus with mixed opinions."""
        reports = {
            "market_structure": AnalystReport(
                analyst="1",
                analyst_name="MARKET_STRUCTURE",
                timestamp="",
                symbol="EURUSD",
                verdict=Verdict.BULLISH,
                confidence=0.8,
                sub_agent_coverage="6/6",
            ),
            "quantitative": AnalystReport(
                analyst="2",
                analyst_name="QUANTITATIVE",
                timestamp="",
                symbol="EURUSD",
                verdict=Verdict.BEARISH,
                confidence=0.7,
                sub_agent_coverage="8/8",
            ),
        }

        weights = {"market_structure": 0.18, "quantitative": 0.14}
        result = cio._calculate_consensus(reports, weights)

        assert result["bullish_votes"] == 1
        assert result["bearish_votes"] == 1
        assert result["distribution_type"] == "BIMODAL"


class TestCIOAnalystRouting:
    """Tests for CIO analyst routing by scan type."""

    @pytest.fixture
    def cio(self):
        from analysts.market_structure.analyst import MarketStructureAnalyst
        from analysts.quantitative.analyst import QuantitativeAnalyst

        analysts = {
            "market_structure": MarketStructureAnalyst(),
            "quantitative": QuantitativeAnalyst(),
        }
        return CIO(analysts)

    def test_pulse_scan_analysts(self, cio):
        """Test Pulse scan uses minimal analysts."""
        from models.enums import ScanType
        analysts = cio._get_analysts_for_scan(ScanType.PULSE)
        assert len(analysts) <= 2

    def test_standard_scan_analysts(self, cio):
        """Test Standard scan uses subset of analysts."""
        from models.enums import ScanType
        analysts = cio._get_analysts_for_scan(ScanType.STANDARD)
        assert len(analysts) >= 2

    def test_deep_scan_analysts(self, cio):
        """Test Deep scan uses all analysts."""
        from models.enums import ScanType
        analysts = cio._get_analysts_for_scan(ScanType.DEEP)
        assert len(analysts) == len(cio.analysts)
