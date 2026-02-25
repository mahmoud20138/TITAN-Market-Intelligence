"""
TITAN MARKET INTELLIGENCE - Chief Intelligence Officer
Master orchestrator that fuses analyst reports into recommendations.
"""

import asyncio
import logging
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone, timedelta

from models import (
    Recommendation,
    AnalystReport,
    MarketContext,
    Verdict,
    RecStatus,
)
from core.constants import (
    BASE_WEIGHTS,
    MIN_ANALYSTS_FOR_RECOMMENDATION,
    STRONG_BUY_THRESHOLD,
    BUY_THRESHOLD,
    LEAN_BULLISH_THRESHOLD,
    LEAN_BEARISH_THRESHOLD,
    SELL_THRESHOLD,
    STRONG_SELL_THRESHOLD,
    STRONG_AGREEMENT_PCT,
    MODERATE_AGREEMENT_PCT,
    WEAK_AGREEMENT_PCT,
    MAX_CIO_TIMEOUT_SECONDS,
    HOT_ANALYST_WEIGHT_BOOST,
    COLD_ANALYST_WEIGHT_PENALTY,
)
from core.event_bus import EventBus, EventMessage, get_event_bus
from core.scheduler import ScanScheduler, get_scheduler, ScanType
from data.bridge import get_data_manager


class CIO:
    """
    Chief Intelligence Officer - Master Agent.

    Collects all 10 analyst reports, fuses them into final recommendations,
    resolves conflicts, generates narratives, manages adaptive weights,
    tracks performance, and coordinates scanning schedules.
    """

    # Analyst IDs
    ANALYST_IDS = {
        "market_structure": "1",
        "quantitative": "2",
        "macro_strategy": "3",
        "sentiment_flow": "4",
        "volatility_regime": "5",
        "sector_rotation": "6",
        "geopolitical": "7",
        "seasonal_cycles": "8",
        "alternative_data": "9",
        "cross_asset": "10",
    }

    def __init__(self, analysts: Dict[str, "SeniorAnalystBase"]):
        """
        Initialize CIO with reference to all senior analysts.

        Args:
            analysts: Dictionary of analyst_id -> SeniorAnalystBase instance
        """
        self.analysts = analysts
        self.event_bus = get_event_bus()
        self.scheduler = get_scheduler(self)
        self.data_manager = get_data_manager()
        self._logger = logging.getLogger("cio")

        # Tracking
        self._active_recommendations: Dict[str, Recommendation] = {}
        self._performance_history: Dict[str, Dict[str, float]] = {}  # analyst_id -> accuracy scores

        # Flag for lazy initialization
        self._instruments_loaded = False

    async def _ensure_instruments_loaded(self) -> None:
        """Lazily load instrument metadata."""
        if not self._instruments_loaded:
            symbols = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]
            await self.data_manager.load_instrument_metadata(symbols)
            self._instruments_loaded = True

    async def run_scan(
        self,
        scan_type: ScanType,
        symbols: Optional[list[str]] = None,
    ) -> List[Recommendation]:
        """
        Run a market scan and return recommendations.

        Args:
            scan_type: Type of scan to run (PULSE/STANDARD/DEEP/STRATEGIC/WEEKLY)
            symbols: Specific symbols to scan, or None for all configured

        Returns:
            List of recommendations generated
        """
        self._logger.info(f"Starting {scan_type} scan", extra={"symbols": symbols})

        # Determine which analysts to run based on scan type
        analysts_to_run = self._get_analysts_for_scan(scan_type)

        # Fetch real market data from MT5 for the target symbol
        target_symbol = symbols[0] if symbols else "EURUSD"
        market_data = None
        context = None

        try:
            timeframes = ["M15", "H1", "H4", "D1", "W1"]
            market_data = await self.data_manager.get_price_data(target_symbol, timeframes)
            self._logger.info(f"Fetched market data for {target_symbol}: price={market_data.current_price}")
        except Exception as e:
            self._logger.warning(f"Could not fetch market data for {target_symbol}: {e}")

        # Build market context
        try:
            now_utc = datetime.now(timezone.utc)
            hour = now_utc.hour + now_utc.minute / 60
            session = "OFF_SESSION"
            if 0 <= hour < 9:
                session = "ASIAN"
            elif 8 <= hour < 16:
                session = "LONDON"
            elif 13 <= hour < 22:
                session = "NY"

            context = MarketContext(
                symbol=target_symbol,
                current_price=market_data.current_price if market_data else 0.0,
                timestamp_utc=now_utc.isoformat(),
                current_session=session,
            )
        except Exception as e:
            self._logger.warning(f"Could not build market context: {e}")

        # Collect reports from analysts
        analyst_reports = {}
        tasks = {}

        for analyst_id in analysts_to_run:
            if analyst_id in self.analysts:
                tasks[analyst_id] = asyncio.create_task(
                    self.analysts[analyst_id].run_analysis(
                        target_symbol,
                        market_data,
                        context,
                    )
                )

        # Wait for all analysts with timeout
        results = await asyncio.gather(
            *tasks.values(),
            return_exceptions=True,
        )

        for analyst_id, result in zip(tasks.keys(), results):
            if isinstance(result, Exception):
                self._logger.error(f"Analyst {analyst_id} error: {result}")
                analyst_reports[analyst_id] = None
            elif result is not None:
                analyst_reports[analyst_id] = result

        # Build recommendations from reports
        recommendations = []

        for symbol in (symbols or ["EURUSD"]):
            # Create market context
            context = MarketContext(
                symbol=symbol,
                current_price=0.0,  # Will be populated
                timestamp_utc=datetime.now(timezone.utc).isoformat(),
                regime="MEAN_REVERTING",
            )

            # Filter reports for this symbol
            symbol_reports = {
                analyst_id: report
                for analyst_id, report in analyst_reports.items()
                if report is not None
            }

            # Check minimum analyst count
            valid_reports = len(symbol_reports)
            if valid_reports < MIN_ANALYSTS_FOR_RECOMMENDATION:
                self._logger.warning(
                    f"Insufficient analysts for {symbol}: {valid_reports}/{len(self.analysts)}"
                )
                continue

            # Build recommendation
            try:
                rec = await self._build_recommendation(
                    symbol, symbol_reports, context, scan_type
                )
                recommendations.append(rec)

                # Store active recommendation
                if rec.id not in self._active_recommendations:
                    self._active_recommendations[rec.id] = rec

            except Exception as e:
                self._logger.error(f"Error building recommendation for {symbol}: {e}")

        self._logger.info(
            f"{scan_type} scan completed",
            extra={"recommendations_generated": len(recommendations)},
        )

        return recommendations

    def _get_analysts_for_scan(self, scan_type: ScanType) -> List[str]:
        """
        Determine which analysts should run based on scan type.
        """
        if scan_type == ScanType.PULSE:
            # Pulse: Minimal analysts for quick update
            return ["market_structure", "cross_asset"]

        elif scan_type == ScanType.STANDARD:
            # Standard: Technical + volatility + rotation
            return [
                "market_structure",
                "quantitative",
                "volatility_regime",
                "sector_rotation",
            ]

        elif scan_type == ScanType.DEEP:
            # Deep: All analysts
            return list(self.analysts.keys())

        elif scan_type == ScanType.STRATEGIC:
            # Strategic: All analysts + weight recalibration
            return list(self.analysts.keys())

        elif scan_type == ScanType.WEEKLY:
            # Weekly: All analysts + full review
            return list(self.analysts.keys())

        return []

    async def _build_recommendation(
        self,
        symbol: str,
        reports: Dict[str, AnalystReport],
        context: MarketContext,
        scan_type: ScanType,
    ) -> Recommendation:
        """
        Build a recommendation from analyst reports.

        This is the core CIO logic: consensus fusion, conflict resolution,
        dynamic weights, scenario building.
        """
        # Apply dynamic weights based on regime and performance
        weights = self._apply_dynamic_weights(reports)

        # Calculate consensus
        consensus_result = self._calculate_consensus(reports, weights)

        # Build recommendation
        rec_id = f"REC-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{symbol}-{uuid.uuid4().hex[:4]}"

        # Determine conviction stars from consensus
        conviction_stars = self._conviction_score_to_stars(consensus_result["score"], consensus_result["agreement"])

        # Determine verdict from composite score
        verdict = self._score_to_verdict(consensus_result["score"])

        return Recommendation(
            id=rec_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            symbol=symbol,
            asset_class="FOREX",
            recommendaton=verdict.value,
            conviction_stars=conviction_stars,
            composite_score=consensus_result["score"],
            confidence_pct=int(consensus_result["confidence"] * 100),
            analyst_agreement=f"{consensus_result['bullish_votes']}/{len(reports)} bullish, "
                           f"{consensus_result['neutral_votes']}/{len(reports)} neutral, "
                           f"{consensus_result['bearish_votes']}/{len(reports)} bearish",
            agreement_distribution=consensus_result["distribution_type"],
            contested=consensus_result["agreement"] < MODERATE_AGREEMENT_PCT / 100,
            expected_direction="UP" if consensus_result["score"] > 0 else "DOWN" if consensus_result["score"] < 0 else "SIDEWAYS",
            expected_magnitude=self._score_to_magnitude(consensus_result["score"]),
            key_targets=[],
            key_invalidation=0.0,
            time_horizon="2-5 DAYS",
            current_price=0.0,
            analyst_verdicts={
                analyst_id: {
                    "verdict": report.verdict,
                    "confidence": report.confidence,
                    "weight_base": BASE_WEIGHTS.get(analyst_id, 0.1),
                    "weight_adjusted": weights[analyst_id],
                    "key_finding": report.key_findings[0] if report.key_findings else "No findings",
                    "sub_agent_health": report.sub_agent_health,
                }
                for analyst_id, report in reports.items()
            },
            market_context=context,
            lifecycle={
                "status": RecStatus.ACTIVE.value,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "valid_until": (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat(),
            },
            meta={
                "scan_type": scan_type.value,
                "processing_time_ms": 0,
            },
        )

    def _apply_dynamic_weights(self, reports: Dict[str, AnalystReport]) -> Dict[str, float]:
        """
        Apply context-aware weight adjustments.

        Adjustments based on:
            - Regime (from Quantitative analyst)
            - Performance history (accuracy tracking)
        """
        weights = BASE_WEIGHTS.copy()

        # TODO: Implement regime-based adjustments
        # TODO: Implement performance-based adjustments

        return weights

    def _calculate_consensus(
        self,
        reports: Dict[str, AnalystReport],
        weights: Dict[str, float],
    ) -> Dict[str, Any]:
        """
        Calculate consensus from all analyst reports.
        """
        numeric_scores = {}
        bullish_votes = 0
        neutral_votes = 0
        bearish_votes = 0

        for analyst_id, report in reports.items():
            if report is None:
                continue

            score = report.verdict.numeric * weights.get(analyst_id, 0.1) * report.confidence

            numeric_scores[analyst_id] = score

            if report.verdict.numeric > 0:
                bullish_votes += 1
            elif report.verdict.numeric < 0:
                bearish_votes += 1
            else:
                neutral_votes += 1

        # Calculate composite score
        total_weight = sum(weights.values())
        if total_weight == 0:
            composite_score = 0
            confidence = 0.5
        else:
            composite_score = sum(numeric_scores.values()) / total_weight
            confidence = min(1.0, abs(composite_score) / 3.0)  # Normalize

        # Calculate agreement percentage
        total_reports = len(reports)
        agreement_pct = (
            max(bullish_votes, bearish_votes, neutral_votes) / total_reports * 100
            if total_reports > 0 else 0
        )

        # Determine distribution type
        max_votes = max(bullish_votes, bearish_votes, neutral_votes)
        is_bimodal = (
            (bullish_votes > 0 and bearish_votes > 0 and bullish_votes == bearish_votes)
            or (bullish_votes == bearish_votes == neutral_votes)
        )

        if is_bimodal:
            distribution_type = "BIMODAL"
        elif max_votes == total_reports:
            distribution_type = "UNIMODAL_CONSENSUS"
        else:
            distribution_type = "UNIMODAL_" + (
                "BULLISH" if bullish_votes == max_votes else "BEARISH" if bearish_votes == max_votes else "NEUTRAL"
            )

        return {
            "score": composite_score,
            "confidence": confidence,
            "agreement": agreement_pct,
            "bullish_votes": bullish_votes,
            "neutral_votes": neutral_votes,
            "bearish_votes": bearish_votes,
            "distribution_type": distribution_type,
        }

    def _score_to_verdict(self, score: float) -> Verdict:
        """Convert composite score to verdict."""
        if score >= STRONG_BUY_THRESHOLD:
            return Verdict.STRONG_BULLISH
        elif score >= BUY_THRESHOLD:
            return Verdict.BULLISH
        elif score >= LEAN_BULLISH_THRESHOLD:
            return Verdict.LEAN_BULLISH
        elif score <= STRONG_SELL_THRESHOLD:
            return Verdict.STRONG_BEARISH
        elif score <= SELL_THRESHOLD:
            return Verdict.BEARISH
        elif score <= LEAN_BEARISH_THRESHOLD:
            return Verdict.LEAN_BEARISH
        else:
            return Verdict.NEUTRAL

    def _score_to_magnitude(self, score: float) -> str:
        """Convert composite score to magnitude description."""
        abs_score = abs(score)
        if abs_score >= 1.2:
            return "EXTREME"
        elif abs_score >= 0.7:
            return "SIGNIFICANT"
        elif abs_score >= 0.3:
            return "MODERATE"
        else:
            return "MINIMAL"

    def _conviction_score_to_stars(self, score: float, agreement: float) -> int:
        """Map score and agreement to conviction stars (1-5)."""
        from core.constants import STARS_STRONG_BUY, STARS_BUY, STARS_LEAN_BULLISH
        from core.constants import STARS_NEUTRAL, STARS_LEAN_BEARISH, STARS_SELL, STARS_STRONG_SELL

        abs_score = abs(score)
        agreement_factor = agreement / 100

        # High agreement boosts conviction
        conviction = abs_score * (1 + agreement_factor)

        if conviction >= STRONG_BUY_THRESHOLD:
            return STARS_STRONG_BUY
        elif conviction >= BUY_THRESHOLD:
            return STARS_BUY
        elif conviction >= LEAN_BULLISH_THRESHOLD:
            return STARS_LEAN_BULLISH
        elif conviction >= -LEAN_BEARISH_THRESHOLD:
            return STARS_LEAN_BEARISH
        elif conviction >= -BUY_THRESHOLD:
            return STARS_SELL
        elif conviction <= -STRONG_BUY_THRESHOLD:
            return STARS_STRONG_SELL
        else:
            return STARS_NEUTRAL

    async def monitor_active_recommendations(self) -> None:
        """
        Pulse scan: Monitor all active recommendations.
        Check for:
            - Price reached targets
            - Price hit invalidation
            - Time expired
        """
        # TODO: Implement active recommendation monitoring
        pass

    async def publish_recommendation(self, rec: Recommendation) -> None:
        """Publish recommendation to event bus for alert dispatch."""
        await self.event_bus.publish(
            EventMessage.create(
                source="CIO",
                target="ALL",
                message_type="ALERT",
                category="NEW_RECOMMENDATION",
                payload={"recommendation": rec.dict()},
            )
        )

    async def start(self) -> None:
        """Start the CIO and all subsystems."""
        self._logger.info("CIO starting")

        # Load instruments
        await self._ensure_instruments_loaded()

        # Start event bus
        # Start scheduler
        await self.scheduler.start()

        # Register scan jobs
        self.scheduler.register_job(
            job_id="pulse_scan",
            scan_type=ScanType.PULSE,
            symbols=["EURUSD", "GBPUSD", "USDJPY"],
            callback=self.run_scan,
        )

        self.scheduler.register_job(
            job_id="standard_scan",
            scan_type=ScanType.STANDARD,
            symbols=[],  # All symbols
            callback=self.run_scan,
        )

        self.scheduler.register_job(
            job_id="deep_scan",
            scan_type=ScanType.DEEP,
            symbols=[],
            callback=self.run_scan,
        )

        self._logger.info("CIO started, scan jobs registered")

    async def stop(self) -> None:
        """Stop the CIO and all subsystems."""
        self._logger.info("CIO stopping")

        # Stop scheduler
        await self.scheduler.stop()


# Global CIO singleton
_cio: Optional[CIO] = None


def get_cio(analysts: Dict[str, "SeniorAnalystBase"] = None) -> CIO:
    """Get or create the global CIO singleton."""
    global _cio
    if _cio is None:
        if analysts is None:
            return None
        _cio = CIO(analysts)
    return _cio


def reset_cio() -> None:
    """Reset the CIO (mainly for testing)."""
    global _cio
    _cio = None
