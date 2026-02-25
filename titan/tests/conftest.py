"""
TITAN MARKET INTELLIGENCE - Test Configuration
Pytest fixtures and configuration.
"""

import pytest
import asyncio
from typing import AsyncGenerator
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def mock_market_data():
    """Mock market data for testing."""
    import numpy as np

    # Create 100 candles
    n = 100
    base_price = 1.1000

    opens = base_price + np.random.randn(n) * 0.001
    highs = opens + np.abs(np.random.randn(n)) * 0.002
    lows = opens - np.abs(np.random.randn(n)) * 0.002
    closes = opens + np.random.randn(n) * 0.001
    volumes = np.random.randint(100, 1000, n)

    return {
        "open": opens.tolist(),
        "high": highs.tolist(),
        "low": lows.tolist(),
        "close": closes.tolist(),
        "volume": volumes.tolist(),
    }


@pytest.fixture
def mock_recommendation():
    """Mock recommendation for testing."""
    return {
        "id": "REC-20240101-120000-EURUSD-ab12",
        "timestamp": "2024-01-01T12:00:00Z",
        "symbol": "EURUSD",
        "asset_class": "FOREX",
        "recommendaton": "BULLISH",
        "conviction_stars": 4,
        "composite_score": 0.85,
        "confidence_pct": 75,
        "analyst_agreement": "5/7 bullish, 2/7 neutral, 0/7 bearish",
        "agreement_distribution": "UNIMODAL_BULLISH",
        "contested": False,
        "expected_direction": "UP",
        "expected_magnitude": "SIGNIFICANT",
        "key_targets": [1.1050, 1.1100],
        "key_invalidation": 1.0950,
        "time_horizon": "2-5 DAYS",
        "current_price": 1.1000,
        "analyst_verdicts": {
            "market_structure": {"verdict": "BULLISH", "confidence": 0.8},
            "quantitative": {"verdict": "BULLISH", "confidence": 0.7},
        },
        "lifecycle": {
            "status": "ACTIVE",
            "created_at": "2024-01-01T12:00:00Z",
            "valid_until": "2024-01-02T12:00:00Z",
        },
    }


@pytest.fixture
def mock_analyst_report():
    """Mock analyst report for testing."""
    from models import AnalystReport, Verdict

    return AnalystReport(
        analyst="1",
        analyst_name="MARKET_STRUCTURE",
        timestamp="2024-01-01T12:00:00Z",
        symbol="EURUSD",
        verdict=Verdict.BULLISH,
        confidence=0.75,
        sub_agent_coverage="6/6",
        key_findings=["Bullish OB detected", "Price in discount zone"],
        sub_agent_health={
            "order_block_detector": "OK",
            "fvg_detector": "OK",
        },
        timeframe_bias={"H1": "BULLISH", "H4": "BULLISH"},
        additional_data={"confluence_count": 3},
    )
