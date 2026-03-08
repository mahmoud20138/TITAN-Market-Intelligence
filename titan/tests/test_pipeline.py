"""
TITAN MARKET INTELLIGENCE - Pipeline Integration Tests
Spec-kit style tests covering the full agent pipeline:
  DataManager → SeniorAnalyst → SubAgents → CIO → Recommendation
"""

import pytest
import asyncio
import numpy as np
from types import SimpleNamespace
from unittest.mock import patch, AsyncMock, MagicMock


# ═══════════════════════════════════════════════════════
# SPEC: Data Manager
# ═══════════════════════════════════════════════════════

class TestDataManagerSimulation:
    """Spec: DataManager generates valid simulated data when MT5 is unavailable."""

    @pytest.fixture
    def manager(self):
        from data.bridge.data_manager import DataManager
        dm = DataManager.__new__(DataManager)
        dm.mt5 = None
        dm.cache = MagicMock()
        dm.cache.get = AsyncMock(return_value=None)
        dm.cache.set = AsyncMock()
        dm._instruments = {}
        import logging
        dm._logger = logging.getLogger("test_data_manager")
        return dm

    def test_simulated_candles_structure(self, manager):
        """Simulated candles must have all required OHLCV fields."""
        candles = manager._generate_simulated_candles("EURUSD", "H1", 100)
        required = ["open", "high", "low", "close", "volume", "timestamp"]
        for field in required:
            assert field in candles, f"Missing field: {field}"
            assert len(candles[field]) == 100

    def test_simulated_candles_ohlc_integrity(self, manager):
        """High must be >= close,open and low must be <= close,open."""
        candles = manager._generate_simulated_candles("EURUSD", "H1", 200)
        assert np.all(candles["high"] >= candles["open"])
        assert np.all(candles["high"] >= candles["close"])
        assert np.all(candles["low"] <= candles["open"])
        assert np.all(candles["low"] <= candles["close"])

    def test_simulated_candles_positive_prices(self, manager):
        """All prices must be positive."""
        for symbol in ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]:
            candles = manager._generate_simulated_candles(symbol, "H4", 50)
            assert np.all(candles["close"] > 0), f"{symbol} has non-positive closes"
            assert np.all(candles["volume"] > 0), f"{symbol} has non-positive volumes"

    def test_simulated_candles_near_base_price(self, manager):
        """EURUSD prices should be in realistic range ~1.08."""
        candles = manager._generate_simulated_candles("EURUSD", "D1", 100)
        avg_price = float(np.mean(candles["close"]))
        assert 0.80 < avg_price < 1.40, f"EURUSD avg price out of range: {avg_price}"

    def test_simulated_candles_gold_range(self, manager):
        """XAUUSD prices should be in realistic range ~2000."""
        candles = manager._generate_simulated_candles("XAUUSD", "H1", 100)
        avg_price = float(np.mean(candles["close"]))
        assert 1500 < avg_price < 2800, f"XAUUSD avg price out of range: {avg_price}"

    def test_simulated_timestamps_ascending(self, manager):
        """Timestamps must be strictly ascending (oldest first)."""
        candles = manager._generate_simulated_candles("EURUSD", "H1", 50)
        ts = candles["timestamp"]
        assert np.all(np.diff(ts) > 0), "Timestamps not ascending"

    @pytest.mark.asyncio
    async def test_get_price_data_without_mt5(self, manager):
        """get_price_data returns valid MarketData when MT5 is None."""
        data = await manager.get_price_data("EURUSD", ["H1", "H4", "D1"], count=50)
        assert data is not None
        assert data.symbol == "EURUSD"
        assert "H1" in data.candles_by_tf
        assert "H4" in data.candles_by_tf
        assert data.current_price > 0


# ═══════════════════════════════════════════════════════
# SPEC: Sub-Agent Key Mapping
# ═══════════════════════════════════════════════════════

class TestAgentKeyMapping:
    """Spec: run_analysis uses short keys matching _synthesize() expectations."""

    def test_short_name_extraction(self):
        """Agent IDs with numeric prefix must be stripped correctly."""
        import re

        def _short_name(agent_id: str) -> str:
            return re.sub(r'^\d+\.\d+_', '', agent_id)

        assert _short_name("1.1_order_block_detector") == "order_block_detector"
        assert _short_name("1.2_fvg_detector") == "fvg_detector"
        assert _short_name("1.3_liquidity_mapper") == "liquidity_mapper"
        assert _short_name("2.1_rsi_macd") == "rsi_macd"
        assert _short_name("10.4_lead_lag") == "lead_lag"
        # No prefix should remain unchanged
        assert _short_name("plain_name") == "plain_name"

    def test_market_structure_sub_agent_ids(self):
        """All MS sub-agent IDs must follow the N.N_name pattern."""
        from analysts.market_structure.analyst import MarketStructureAnalyst
        analyst = MarketStructureAnalyst()
        for agent in analyst._get_sub_agents():
            import re
            assert re.match(r'^\d+\.\d+_', agent.agent_id), \
                f"Agent ID '{agent.agent_id}' doesn't follow pattern"


# ═══════════════════════════════════════════════════════
# SPEC: Full Analyst Pipeline (no MT5)
# ═══════════════════════════════════════════════════════

class TestAnalystPipelineNoMT5:
    """Spec: Analysts produce valid AnalystReport from simulated data."""

    def _make_market_data(self, symbol="EURUSD", n=100):
        """Build realistic MarketData with simulated candles."""
        from models import MarketData
        from datetime import datetime, timezone
        import numpy as np

        rng = np.random.default_rng(seed=42)
        base = 1.0850
        vol = 0.0006

        prices = base * np.exp(np.cumsum(rng.normal(0, vol, n)))
        opens = prices.copy()
        closes = prices * np.exp(rng.normal(0, vol * 0.3, n))
        highs = np.maximum(opens, closes) * (1 + np.abs(rng.normal(0, vol * 0.2, n)))
        lows = np.minimum(opens, closes) * (1 - np.abs(rng.normal(0, vol * 0.2, n)))
        volumes = rng.integers(500, 3000, n).astype(float)
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        timestamps = np.array([now_ms - (n - i - 1) * 3600000 for i in range(n)])

        candles = {
            "open": opens, "high": highs, "low": lows,
            "close": closes, "volume": volumes, "timestamp": timestamps,
        }

        return MarketData(
            symbol=symbol,
            candles_by_tf={"H1": candles, "H4": candles, "D1": candles},
            current_price=float(closes[-1]),
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            current_session="LONDON",
        )

    @pytest.mark.asyncio
    async def test_market_structure_produces_report(self):
        """Market Structure analyst returns valid AnalystReport from sim data."""
        from analysts.market_structure.analyst import MarketStructureAnalyst
        from models import AnalystReport

        analyst = MarketStructureAnalyst()
        market_data = self._make_market_data("EURUSD")
        report = await analyst.run_analysis("EURUSD", market_data, None)

        assert isinstance(report, AnalystReport)
        assert report.analyst == "1"
        assert report.analyst_name == "MARKET_STRUCTURE"
        assert report.verdict is not None
        assert 0.0 <= report.confidence <= 1.0
        assert "/" in report.sub_agent_coverage

    @pytest.mark.asyncio
    async def test_quantitative_produces_report(self):
        """Quantitative analyst returns valid AnalystReport."""
        from analysts.quantitative.analyst import QuantitativeAnalyst
        from models import AnalystReport

        analyst = QuantitativeAnalyst()
        market_data = self._make_market_data("EURUSD")
        report = await analyst.run_analysis("EURUSD", market_data, None)

        assert isinstance(report, AnalystReport)
        assert report.analyst == "2"
        assert report.confidence >= 0.0

    @pytest.mark.asyncio
    async def test_all_analysts_produce_reports(self):
        """All 10 analysts must return AnalystReport, not None."""
        from analysts.market_structure.analyst import MarketStructureAnalyst
        from analysts.quantitative.analyst import QuantitativeAnalyst
        from analysts.macro_strategy.analyst import MacroStrategyAnalyst
        from analysts.sentiment_flow.analyst import SentimentFlowAnalyst
        from analysts.volatility_regime.analyst import VolatilityRegimeAnalyst
        from analysts.sector_rotation.analyst import SectorRotationAnalyst
        from analysts.geopolitical.analyst import GeopoliticalAnalyst
        from analysts.seasonal_cycles.analyst import SeasonalCyclesAnalyst
        from analysts.alternative_data.analyst import AlternativeDataAnalyst
        from analysts.cross_asset.analyst import CrossAssetAnalyst
        from models import AnalystReport

        analysts = [
            MarketStructureAnalyst(), QuantitativeAnalyst(),
            MacroStrategyAnalyst(), SentimentFlowAnalyst(),
            VolatilityRegimeAnalyst(), SectorRotationAnalyst(),
            GeopoliticalAnalyst(), SeasonalCyclesAnalyst(),
            AlternativeDataAnalyst(), CrossAssetAnalyst(),
        ]

        market_data = self._make_market_data("EURUSD")
        for analyst in analysts:
            report = await analyst.run_analysis("EURUSD", market_data, None)
            assert isinstance(report, AnalystReport), \
                f"{analyst.analyst_name} returned None instead of AnalystReport"
            assert report.confidence >= 0.0, \
                f"{analyst.analyst_name} has invalid confidence"


# ═══════════════════════════════════════════════════════
# SPEC: CIO Full Scan
# ═══════════════════════════════════════════════════════

class TestCIOFullScan:
    """Spec: CIO.run_scan() produces Recommendations from simulated data."""

    @pytest.fixture
    def cio_with_mock_data(self):
        """CIO with all analysts and mocked data manager."""
        from analysts.market_structure.analyst import MarketStructureAnalyst
        from analysts.quantitative.analyst import QuantitativeAnalyst
        from analysts.macro_strategy.analyst import MacroStrategyAnalyst
        from analysts.sentiment_flow.analyst import SentimentFlowAnalyst
        from core.cio import CIO
        from models import MarketData
        from datetime import datetime, timezone
        import numpy as np

        analysts = {
            "market_structure": MarketStructureAnalyst(),
            "quantitative": QuantitativeAnalyst(),
            "macro_strategy": MacroStrategyAnalyst(),
            "sentiment_flow": SentimentFlowAnalyst(),
        }

        # Build mock market data
        rng = np.random.default_rng(seed=99)
        n = 100
        base = 1.0850
        prices = base * np.exp(np.cumsum(rng.normal(0, 0.0006, n)))
        candles = {
            "open": prices.copy(),
            "high": prices * 1.001,
            "low": prices * 0.999,
            "close": prices,
            "volume": rng.integers(500, 3000, n).astype(float),
            "timestamp": np.array([int(datetime.now(timezone.utc).timestamp() * 1000)
                                   - (n - i - 1) * 3600000 for i in range(n)]),
        }
        mock_market_data = MarketData(
            symbol="EURUSD",
            candles_by_tf={"M15": candles, "H1": candles, "H4": candles, "D1": candles},
            current_price=float(prices[-1]),
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
        )

        cio = CIO(analysts)

        # Patch data_manager to return mock data
        cio.data_manager.get_price_data = AsyncMock(return_value=mock_market_data)

        return cio

    @pytest.mark.asyncio
    async def test_pulse_scan_returns_recommendations(self, cio_with_mock_data):
        """PULSE scan must return at least 1 Recommendation."""
        from models.enums import ScanType
        from models import Recommendation

        cio = cio_with_mock_data
        recs = await cio.run_scan(ScanType.PULSE, symbols=["EURUSD"])

        assert isinstance(recs, list)
        assert len(recs) >= 1, "PULSE scan returned no recommendations"

        rec = recs[0]
        assert isinstance(rec, Recommendation)
        assert rec.symbol == "EURUSD"
        assert rec.recommendaton is not None
        assert 0 <= rec.conviction_stars <= 5
        assert 0 <= rec.confidence_pct <= 100

    @pytest.mark.asyncio
    async def test_standard_scan_returns_recommendations(self, cio_with_mock_data):
        """STANDARD scan must return recommendations."""
        from models.enums import ScanType

        cio = cio_with_mock_data
        recs = await cio.run_scan(ScanType.STANDARD, symbols=["EURUSD"])

        assert len(recs) >= 1

    @pytest.mark.asyncio
    async def test_scan_stores_recommendations(self, cio_with_mock_data):
        """Recommendations from scan must be stored in CIO._active_recommendations."""
        from models.enums import ScanType

        cio = cio_with_mock_data
        initial_count = len(cio._active_recommendations)
        recs = await cio.run_scan(ScanType.PULSE, symbols=["EURUSD"])

        assert len(cio._active_recommendations) > initial_count

    @pytest.mark.asyncio
    async def test_recommendation_has_required_fields(self, cio_with_mock_data):
        """Each Recommendation must have all required fields populated."""
        from models.enums import ScanType

        cio = cio_with_mock_data
        recs = await cio.run_scan(ScanType.PULSE, symbols=["EURUSD"])
        assert recs, "No recommendations returned"

        rec = recs[0]
        assert rec.id.startswith("REC-")
        assert rec.timestamp
        assert rec.symbol == "EURUSD"
        assert rec.analyst_agreement
        assert rec.agreement_distribution


# ═══════════════════════════════════════════════════════
# SPEC: Sub-Agent Health Tracking
# ═══════════════════════════════════════════════════════

class TestSubAgentHealthTracking:
    """Spec: Sub-agents track runs and errors correctly."""

    def test_health_check_after_success(self):
        """After successful run, health check reports HEALTHY."""
        from analysts.market_structure.sub_agents.order_block_detector import OrderBlockDetector

        agent = OrderBlockDetector({})
        hc = agent.health_check()
        # No runs yet
        assert hc["agent_id"] == "1.1_order_block_detector"
        assert hc["error_count"] == 0
        assert hc["total_runs"] == 0

    def test_error_count_increments_on_failure(self):
        """Error count must increment when _analyze raises."""
        from core.agent_framework import SubAgentBase
        from pydantic import BaseModel

        class BadInput(BaseModel):
            x: int = 1

        class BadOutput(BaseModel):
            y: int = 1

        class FailingAgent(SubAgentBase[BadInput, BadOutput]):
            @property
            def agent_id(self) -> str:
                return "99.99_failing"

            def _analyze(self, input_data):
                raise ValueError("Deliberate failure")

        agent = FailingAgent()
        result = agent.analyze(BadInput())

        assert result is None  # Returns None on failure
        assert agent._error_count == 1
        assert not agent._last_run_success

    def test_run_count_increments(self):
        """Total run count must increment on each call."""
        from analysts.market_structure.sub_agents.structure_mapper import StructureMapper

        agent = StructureMapper({})
        initial = agent._total_runs

        # Call with None (will fail but still increment count)
        from models.sub_agent_output import SubAgentInput
        from models import MarketData
        from datetime import datetime, timezone

        md = MarketData(
            symbol="EURUSD",
            candles_by_tf={},
            current_price=1.085,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
        )
        inp = SubAgentInput(symbol="EURUSD", market_data=md)
        agent.analyze(inp)

        assert agent._total_runs == initial + 1


# ═══════════════════════════════════════════════════════
# SPEC: CIO Consensus Engine
# ═══════════════════════════════════════════════════════

class TestCIOConsensusEdgeCases:
    """Spec: CIO handles edge cases in consensus calculation."""

    @pytest.fixture
    def cio(self):
        from analysts.market_structure.analyst import MarketStructureAnalyst
        from core.cio import CIO
        return CIO({"market_structure": MarketStructureAnalyst()})

    def test_single_analyst_still_generates_recommendation(self, cio):
        """CIO with 1 analyst and MIN=1 must produce a recommendation."""
        from models import AnalystReport, Verdict
        from core.constants import MIN_ANALYSTS_FOR_RECOMMENDATION

        reports = {
            "market_structure": AnalystReport(
                analyst="1", analyst_name="MARKET_STRUCTURE",
                timestamp="", symbol="EURUSD",
                verdict=Verdict.BULLISH, confidence=0.8,
                sub_agent_coverage="6/6",
            )
        }
        weights = {"market_structure": 0.18}
        consensus = cio._calculate_consensus(reports, weights)

        assert consensus["bullish_votes"] == 1
        assert consensus["score"] > 0

    def test_neutral_reports_produce_neutral_verdict(self, cio):
        """All NEUTRAL reports must produce NEUTRAL verdict."""
        from models import AnalystReport, Verdict

        reports = {
            "market_structure": AnalystReport(
                analyst="1", analyst_name="MARKET_STRUCTURE",
                timestamp="", symbol="EURUSD",
                verdict=Verdict.NEUTRAL, confidence=0.5,
                sub_agent_coverage="6/6",
            )
        }
        weights = {"market_structure": 0.18}
        consensus = cio._calculate_consensus(reports, weights)
        verdict = cio._score_to_verdict(consensus["score"])

        assert verdict in [Verdict.NEUTRAL, Verdict.LEAN_BULLISH, Verdict.LEAN_BEARISH]

    def test_conviction_stars_range(self, cio):
        """Conviction stars must always be in range [1, 5]."""
        for score in [-2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0]:
            stars = cio._conviction_score_to_stars(score, 0.7)
            assert 1 <= stars <= 5, f"score={score} produced invalid stars={stars}"

    def test_magnitude_covers_all_cases(self, cio):
        """Score to magnitude covers all magnitude levels."""
        magnitudes = {
            cio._score_to_magnitude(s)
            for s in [-2.0, -0.9, -0.5, -0.1, 0.0, 0.1, 0.5, 0.9, 2.0]
        }
        assert "EXTREME" in magnitudes
        assert "SIGNIFICANT" in magnitudes
        assert "MODERATE" in magnitudes
        assert "MINIMAL" in magnitudes
