"""
TITAN MARKET INTELLIGENCE - Database Repository
Data access layer for recommendations and performance tracking.
"""

import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone, timedelta, date
from decimal import Decimal
import json

from .schema import get_db_pool


logger = logging.getLogger("repository")


class RecommendationRepository:
    """
    Repository for recommendation CRUD operations.
    """

    async def create(self, recommendation: Dict[str, Any]) -> str:
        """
        Store a new recommendation.

        Args:
            recommendation: Recommendation dictionary

        Returns:
            Recommendation ID
        """
        pool = get_db_pool()
        if not pool:
            raise RuntimeError("Database not initialized")

        async with pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO recommendations (
                    id, symbol, asset_class, recommendation, conviction_stars,
                    composite_score, confidence_pct, analyst_agreement,
                    agreement_distribution, contested, expected_direction,
                    expected_magnitude, key_targets, key_invalidation,
                    time_horizon, current_price, analyst_verdicts,
                    status, created_at, valid_until
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20)
            """,
                recommendation.get("id"),
                recommendation.get("symbol"),
                recommendation.get("asset_class"),
                recommendation.get("recommendaton"),  # Note: typo in model
                recommendation.get("conviction_stars"),
                recommendation.get("composite_score"),
                recommendation.get("confidence_pct"),
                recommendation.get("analyst_agreement"),
                recommendation.get("agreement_distribution"),
                recommendation.get("contested"),
                recommendation.get("expected_direction"),
                recommendation.get("expected_magnitude"),
                json.dumps(recommendation.get("key_targets", [])),
                recommendation.get("key_invalidation"),
                recommendation.get("time_horizon"),
                recommendation.get("current_price"),
                json.dumps(recommendation.get("analyst_verdicts", {})),
                "ACTIVE",
                datetime.now(timezone.utc),
                datetime.fromisoformat(recommendation["lifecycle"]["valid_until"].replace("Z", "+00:00"))
                if recommendation.get("lifecycle", {}).get("valid_until") else None,
            )

        logger.info(f"Created recommendation: {recommendation.get('id')}")
        return recommendation.get("id")

    async def get_by_id(self, rec_id: str) -> Optional[Dict[str, Any]]:
        """Get recommendation by ID."""
        pool = get_db_pool()
        if not pool:
            return None

        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM recommendations WHERE id = $1",
                rec_id
            )

        if row:
            return dict(row)
        return None

    async def get_active(
        self,
        symbol: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Get active recommendations.

        Args:
            symbol: Filter by symbol (optional)
            limit: Maximum results
            offset: Pagination offset

        Returns:
            List of active recommendations
        """
        pool = get_db_pool()
        if not pool:
            return []

        async with pool.acquire() as conn:
            if symbol:
                rows = await conn.fetch("""
                    SELECT * FROM recommendations
                    WHERE status = 'ACTIVE' AND symbol = $1
                    ORDER BY created_at DESC
                    LIMIT $2 OFFSET $3
                """, symbol, limit, offset)
            else:
                rows = await conn.fetch("""
                    SELECT * FROM recommendations
                    WHERE status = 'ACTIVE'
                    ORDER BY created_at DESC
                    LIMIT $1 OFFSET $2
                """, limit, offset)

        return [dict(row) for row in rows]

    async def update_status(
        self,
        rec_id: str,
        status: str,
        close_reason: Optional[str] = None,
        actual_outcome: Optional[str] = None,
        pnl_pct: Optional[float] = None
    ) -> bool:
        """
        Update recommendation status.

        Args:
            rec_id: Recommendation ID
            status: New status
            close_reason: Reason for closing
            actual_outcome: Actual outcome (HIT/MISS)
            pnl_pct: P&L percentage

        Returns:
            True if updated
        """
        pool = get_db_pool()
        if not pool:
            return False

        async with pool.acquire() as conn:
            result = await conn.execute("""
                UPDATE recommendations
                SET status = $2,
                    close_reason = $3,
                    actual_outcome = $4,
                    pnl_pct = $5,
                    closed_at = CASE WHEN $2 IN ('TARGET_HIT', 'INVALIDATED', 'EXPIRED', 'CANCELLED')
                                     THEN NOW() ELSE closed_at END,
                    updated_at = NOW()
                WHERE id = $1
            """, rec_id, status, close_reason, actual_outcome, pnl_pct)

        return result != "UPDATE 0"

    async def count_active(self, symbol: Optional[str] = None) -> int:
        """Count active recommendations."""
        pool = get_db_pool()
        if not pool:
            return 0

        async with pool.acquire() as conn:
            if symbol:
                count = await conn.fetchval(
                    "SELECT COUNT(*) FROM recommendations WHERE status = 'ACTIVE' AND symbol = $1",
                    symbol
                )
            else:
                count = await conn.fetchval(
                    "SELECT COUNT(*) FROM recommendations WHERE status = 'ACTIVE'"
                )

        return count or 0

    async def get_recent(
        self,
        days: int = 7,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get recent recommendations from last N days."""
        pool = get_db_pool()
        if not pool:
            return []

        async with pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT * FROM recommendations
                WHERE created_at >= NOW() - INTERVAL '%s days'
                ORDER BY created_at DESC
                LIMIT $1
            """, limit)

        return [dict(row) for row in rows]


class PerformanceRepository:
    """
    Repository for performance tracking and analytics.
    """

    async def record_analyst_prediction(
        self,
        analyst_id: str,
        analyst_name: str,
        symbol: str,
        verdict: str,
        confidence: float,
        recommendation_id: str
    ) -> None:
        """Record an analyst prediction for later accuracy tracking."""
        pool = get_db_pool()
        if not pool:
            return

        async with pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO analyst_performance (
                    analyst_id, analyst_name, symbol, verdict,
                    confidence, recommendation_id
                ) VALUES ($1, $2, $3, $4, $5, $6)
            """, analyst_id, analyst_name, symbol, verdict, confidence, recommendation_id)

    async def update_analyst_accuracy(
        self,
        recommendation_id: str,
        was_correct: bool
    ) -> None:
        """Update analyst predictions with correctness."""
        pool = get_db_pool()
        if not pool:
            return

        async with pool.acquire() as conn:
            await conn.execute("""
                UPDATE analyst_performance
                SET was_correct = $2
                WHERE recommendation_id = $1
            """, recommendation_id, was_correct)

    async def get_analyst_accuracy(
        self,
        analyst_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get analyst accuracy statistics.

        Args:
            analyst_id: Analyst ID
            days: Lookback period

        Returns:
            Accuracy statistics
        """
        pool = get_db_pool()
        if not pool:
            return {"accuracy": 0.0, "total": 0}

        async with pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT
                    COUNT(*) as total,
                    COUNT(was_correct) as evaluated,
                    SUM(CASE WHEN was_correct = TRUE THEN 1 ELSE 0 END) as correct,
                    AVG(confidence) as avg_confidence
                FROM analyst_performance
                WHERE analyst_id = $1
                  AND created_at >= NOW() - INTERVAL '%s days'
            """, analyst_id)

        if row and row["evaluated"]:
            accuracy = row["correct"] / row["evaluated"]
            return {
                "accuracy": float(accuracy),
                "total": row["total"],
                "evaluated": row["evaluated"],
                "correct": row["correct"],
                "avg_confidence": float(row["avg_confidence"]) if row["avg_confidence"] else 0.0,
            }

        return {"accuracy": 0.0, "total": row["total"] if row else 0}

    async def get_overall_performance(self, days: int = 30) -> Dict[str, Any]:
        """Get overall system performance."""
        pool = get_db_pool()
        if not pool:
            return {}

        async with pool.acquire() as conn:
            row = await conn.fetchrow("""
                SELECT
                    COUNT(*) as total,
                    COUNT(CASE WHEN status IN ('TARGET_HIT', 'INVALIDATED', 'EXPIRED') END) as closed,
                    SUM(CASE WHEN actual_outcome = 'HIT' THEN 1 ELSE 0 END) as hits,
                    SUM(CASE WHEN actual_outcome = 'MISS' THEN 1 ELSE 0 END) as misses,
                    AVG(confidence_pct) as avg_confidence,
                    AVG(conviction_stars) as avg_conviction,
                    AVG(pnl_pct) as avg_pnl
                FROM recommendations
                WHERE created_at >= NOW() - INTERVAL '%s days'
            """)

        if row:
            total_closed = (row["hits"] or 0) + (row["misses"] or 0)
            hit_rate = (row["hits"] / total_closed) if total_closed > 0 else 0

            return {
                "total_recommendations": row["total"] or 0,
                "closed_recommendations": row["closed"] or 0,
                "hits": row["hits"] or 0,
                "misses": row["misses"] or 0,
                "hit_rate": float(hit_rate),
                "avg_confidence": float(row["avg_confidence"]) if row["avg_confidence"] else 0,
                "avg_conviction": float(row["avg_conviction"]) if row["avg_conviction"] else 0,
                "avg_pnl": float(row["avg_pnl"]) if row["avg_pnl"] else 0,
            }

        return {}

    async def record_daily_summary(self) -> None:
        """Record daily performance summary."""
        pool = get_db_pool()
        if not pool:
            return

        today = date.today()

        async with pool.acquire() as conn:
            # Get today's stats
            stats = await conn.fetchrow("""
                SELECT
                    COUNT(*) as total,
                    COUNT(CASE WHEN status = 'ACTIVE' END) as active,
                    COUNT(CASE WHEN DATE(closed_at) = $1 THEN 1 END) as closed,
                    SUM(CASE WHEN DATE(closed_at) = $1 AND actual_outcome = 'HIT' THEN 1 ELSE 0 END) as hits,
                    SUM(CASE WHEN DATE(closed_at) = $1 AND actual_outcome = 'MISS' THEN 1 ELSE 0 END) as misses,
                    AVG(CASE WHEN DATE(created_at) = $1 THEN confidence_pct END) as avg_confidence,
                    AVG(CASE WHEN DATE(closed_at) = $1 THEN pnl_pct END) as avg_pnl
                FROM recommendations
            """, today)

            closed = (stats["hits"] or 0) + (stats["misses"] or 0)
            hit_rate = (stats["hits"] / closed) if closed > 0 else None

            # Upsert daily summary
            await conn.execute("""
                INSERT INTO performance_daily (
                    date, total_recommendations, active_recommendations,
                    closed_recommendations, hit_count, miss_count,
                    hit_rate, avg_conviction, total_pnl_pct
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                ON CONFLICT (date) DO UPDATE SET
                    total_recommendations = $2,
                    active_recommendations = $3,
                    closed_recommendations = $4,
                    hit_count = $5,
                    miss_count = $6,
                    hit_rate = $7,
                    avg_conviction = $8,
                    total_pnl_pct = $9
            """,
                today,
                stats["total"] or 0,
                stats["active"] or 0,
                stats["closed"] or 0,
                stats["hits"] or 0,
                stats["misses"] or 0,
                hit_rate,
                float(stats["avg_confidence"]) if stats["avg_confidence"] else None,
                float(stats["avg_pnl"]) if stats["avg_pnl"] else None,
            )

    async def get_equity_curve(self, days: int = 90) -> List[Dict[str, Any]]:
        """Get equity curve data."""
        pool = get_db_pool()
        if not pool:
            return []

        async with pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT
                    date,
                    SUM(total_pnl_pct) OVER (ORDER BY date) as cumulative_pnl,
                    hit_rate,
                    total_recommendations
                FROM performance_daily
                WHERE date >= CURRENT_DATE - INTERVAL '%s days'
                ORDER BY date
            """)

        return [dict(row) for row in rows]


# Repository instances
_recommendation_repo: Optional[RecommendationRepository] = None
_performance_repo: Optional[PerformanceRepository] = None


def get_recommendation_repository() -> RecommendationRepository:
    """Get the recommendation repository."""
    global _recommendation_repo
    if _recommendation_repo is None:
        _recommendation_repo = RecommendationRepository()
    return _recommendation_repo


def get_performance_repository() -> PerformanceRepository:
    """Get the performance repository."""
    global _performance_repo
    if _performance_repo is None:
        _performance_repo = PerformanceRepository()
    return _performance_repo
