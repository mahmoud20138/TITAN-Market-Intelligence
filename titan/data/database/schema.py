"""
TITAN MARKET INTELLIGENCE - Database Schema
PostgreSQL schema initialization and connection management.
"""

import logging
from typing import Optional
import asyncpg
from datetime import datetime, timezone


logger = logging.getLogger("database")

# Global connection pool
_db_pool: Optional[asyncpg.Pool] = None


# SQL Schema
SCHEMA_SQL = """
-- ═══ RECOMMENDATIONS ═══
CREATE TABLE IF NOT EXISTS recommendations (
    id VARCHAR(50) PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    asset_class VARCHAR(20) NOT NULL,
    recommendation VARCHAR(30) NOT NULL,
    conviction_stars INTEGER NOT NULL,
    composite_score FLOAT NOT NULL,
    confidence_pct INTEGER NOT NULL,
    analyst_agreement TEXT,
    agreement_distribution VARCHAR(30),
    contested BOOLEAN DEFAULT FALSE,
    expected_direction VARCHAR(10),
    expected_magnitude VARCHAR(20),
    key_targets JSONB,
    key_invalidation FLOAT,
    time_horizon VARCHAR(20),
    current_price FLOAT,
    analyst_verdicts JSONB,
    status VARCHAR(20) DEFAULT 'ACTIVE',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    valid_until TIMESTAMP WITH TIME ZONE,
    closed_at TIMESTAMP WITH TIME ZONE,
    close_reason VARCHAR(50),
    actual_outcome VARCHAR(20),
    pnl_pct FLOAT
);

CREATE INDEX IF NOT EXISTS idx_recommendations_symbol ON recommendations(symbol);
CREATE INDEX IF NOT EXISTS idx_recommendations_status ON recommendations(status);
CREATE INDEX IF NOT EXISTS idx_recommendations_created_at ON recommendations(created_at);

-- ═══ ANALYST PERFORMANCE ═══
CREATE TABLE IF NOT EXISTS analyst_performance (
    id SERIAL PRIMARY KEY,
    analyst_id VARCHAR(20) NOT NULL,
    analyst_name VARCHAR(50) NOT NULL,
    symbol VARCHAR(20),
    verdict VARCHAR(30),
    confidence FLOAT,
    was_correct BOOLEAN,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    recommendation_id VARCHAR(50) REFERENCES recommendations(id)
);

CREATE INDEX IF NOT EXISTS idx_analyst_performance_analyst_id ON analyst_performance(analyst_id);
CREATE INDEX IF NOT EXISTS idx_analyst_performance_was_correct ON analyst_performance(was_correct);

-- ═══ SYSTEM EVENTS ═══
CREATE TABLE IF NOT EXISTS system_events (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    source VARCHAR(50),
    message TEXT,
    data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_system_events_type ON system_events(event_type);
CREATE INDEX IF NOT EXISTS idx_system_events_created_at ON system_events(created_at);

-- ═══ MARKET DATA CACHE ═══
CREATE TABLE IF NOT EXISTS market_data_cache (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    timeframe VARCHAR(10) NOT NULL,
    data JSONB NOT NULL,
    cached_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    UNIQUE(symbol, timeframe)
);

CREATE INDEX IF NOT EXISTS idx_market_data_cache_expires ON market_data_cache(expires_at);

-- ═══ PERFORMANCE DAILY SUMMARY ═══
CREATE TABLE IF NOT EXISTS performance_daily (
    id SERIAL PRIMARY KEY,
    date DATE NOT NULL UNIQUE,
    total_recommendations INTEGER DEFAULT 0,
    active_recommendations INTEGER DEFAULT 0,
    closed_recommendations INTEGER DEFAULT 0,
    hit_count INTEGER DEFAULT 0,
    miss_count INTEGER DEFAULT 0,
    hit_rate FLOAT,
    avg_conviction FLOAT,
    total_pnl_pct FLOAT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ═══ ANALYST ACCURACY ═══
CREATE TABLE IF NOT EXISTS analyst_accuracy (
    id SERIAL PRIMARY KEY,
    analyst_id VARCHAR(20) NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    total_predictions INTEGER DEFAULT 0,
    correct_predictions INTEGER DEFAULT 0,
    accuracy FLOAT,
    avg_confidence FLOAT,
    UNIQUE(analyst_id, period_start, period_end)
);
"""


async def init_database(database_url: str, min_pool_size: int = 5, max_pool_size: int = 20) -> asyncpg.Pool:
    """
    Initialize database connection pool and create schema.

    Args:
        database_url: PostgreSQL connection URL
        min_pool_size: Minimum pool connections
        max_pool_size: Maximum pool connections

    Returns:
        asyncpg connection pool
    """
    global _db_pool

    logger.info("Initializing database connection pool...")

    _db_pool = await asyncpg.create_pool(
        database_url,
        min_size=min_pool_size,
        max_size=max_pool_size,
    )

    # Create schema
    async with _db_pool.acquire() as conn:
        await conn.execute(SCHEMA_SQL)
        logger.info("Database schema created/verified")

    logger.info("Database initialized successfully")
    return _db_pool


async def get_db_pool() -> Optional[asyncpg.Pool]:
    """Get the global database connection pool."""
    return _db_pool


async def close_database() -> None:
    """Close the database connection pool."""
    global _db_pool

    if _db_pool:
        await _db_pool.close()
        _db_pool = None
        logger.info("Database connection pool closed")
