"""
TITAN MARKET INTELLIGENCE - Scan Scheduler
APScheduler-based scan management for different scan types.
"""

import asyncio
import logging
from typing import Dict, Callable, Any, Optional
from datetime import datetime, timezone, time, timedelta
from enum import Enum

from models.enums import ScanType
from models.market_context import MarketContext


class ScanType(str, Enum):
    """Scan type enumeration."""
    PULSE = "PULSE"
    STANDARD = "STANDARD"
    DEEP = "DEEP"
    STRATEGIC = "STRATEGIC"
    WEEKLY = "WEEKLY"


class ScanJob:
    """
    Represents a scheduled scan job.

    Each job has a scan type and associated symbols.
    """

    def __init__(
        self,
        scan_type: ScanType,
        symbols: list[str],
        callback: Callable,
    ):
        self.scan_type = scan_type
        self.symbols = symbols
        self.callback = callback
        self.last_run: Optional[datetime] = None
        self.next_run: Optional[datetime] = None
        self.is_running = False

    def __repr__(self) -> str:
        return f"ScanJob({self.scan_type}, {len(self.symbols)} symbols)"


class ScanScheduler:
    """
    Manages all scan schedules and triggers.

    Features:
        - Multiple scan types with different intervals
        - Symbol-specific or all-symbols scans
        - Async job execution
        - Job status tracking
    """

    # Default scan intervals (seconds)
    DEFAULT_INTERVALS = {
        ScanType.PULSE: 90,      # 1.5 minutes
        ScanType.STANDARD: 900,   # 15 minutes
        ScanType.DEEP: 3600,       # 1 hour
        ScanType.STRATEGIC: 86400, # 24 hours
        ScanType.WEEKLY: 604800,    # 7 days
    }

    def __init__(self, cio_instance=None):
        """
        Initialize scan scheduler.

        Args:
            cio_instance: Reference to CIO for triggering scans.
        """
        self.cio = cio_instance
        self._jobs: Dict[str, ScanJob] = {}
        self._is_running = False
        self._task: Optional[asyncio.Task] = None
        self._logger = logging.getLogger("scan_scheduler")

    def register_job(
        self,
        job_id: str,
        scan_type: ScanType,
        symbols: list[str],
        callback: Callable,
        interval_seconds: Optional[int] = None,
    ) -> None:
        """
        Register a new scan job.

        Args:
            job_id: Unique identifier for this job
            scan_type: Type of scan (PULSE/STANDARD/DEEP/etc)
            symbols: List of symbols to scan
            callback: Async function to execute
            interval_seconds: Override default interval
        """
        if interval_seconds is None:
            interval_seconds = self.DEFAULT_INTERVALS.get(scan_type, 300)

        job = ScanJob(
            scan_type=scan_type,
            symbols=symbols,
            callback=callback,
        )

        # Calculate next run time
        next_run = datetime.now(timezone.utc) + timedelta(seconds=interval_seconds)
        job.next_run = next_run

        self._jobs[job_id] = job

        self._logger.info(
            f"Job registered: {job_id} ({scan_type})",
            extra={
                "interval_seconds": interval_seconds,
                "symbols": len(symbols),
                "next_run": next_run.isoformat(),
            },
        )

    async def unregister_job(self, job_id: str) -> None:
        """Remove a registered job."""
        if job_id in self._jobs:
            del self._jobs[job_id]
            self._logger.info(f"Job unregistered: {job_id}")

    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific job."""
        if job_id not in self._jobs:
            return None

        job = self._jobs[job_id]
        return {
            "scan_type": job.scan_type,
            "symbols": job.symbols,
            "last_run": job.last_run.isoformat() if job.last_run else None,
            "next_run": job.next_run.isoformat() if job.next_run else None,
            "is_running": job.is_running,
        }

    def get_all_jobs(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all jobs."""
        return {
            job_id: self.get_job_status(job_id)
            for job_id in self._jobs
        }

    async def start(self) -> None:
        """Start the scheduler and begin executing jobs."""
        if self._is_running:
            self._logger.warning("Scheduler is already running")
            return

        self._is_running = True
        self._logger.info("Scan scheduler starting")

        self._task = asyncio.create_task(self._scheduler_loop())

    async def stop(self) -> None:
        """Stop the scheduler."""
        if not self._is_running:
            return

        self._is_running = False
        self._logger.info("Scan scheduler stopping")

        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def _scheduler_loop(self) -> None:
        """Main scheduler loop - checks for due jobs and executes them."""
        while self._is_running:
            now = datetime.now(timezone.utc)

            # Check each job
            for job_id, job in self._jobs.items():
                if job.next_run and job.next_run <= now and not job.is_running:
                    await self._execute_job(job_id, job)

            # Wait before next check
            await asyncio.sleep(10)  # Check every 10 seconds

    async def _execute_job(self, job_id: str, job: ScanJob) -> None:
        """Execute a single job."""
        self._logger.info(
            f"Executing job: {job_id} ({job.scan_type})",
            extra={"symbols": job.symbols},
        )

        job.is_running = True
        job.last_run = datetime.now(timezone.utc)

        try:
            # Execute the callback
            if asyncio.iscoroutinefunction(job.callback):
                await job.callback(job.symbols, job.scan_type)
            else:
                job.callback(job.symbols, job.scan_type)

            # Update next run time
            interval = self.DEFAULT_INTERVALS.get(job.scan_type, 300)
            job.next_run = datetime.now(timezone.utc) + timedelta(seconds=interval)

            self._logger.info(
                f"Job completed: {job_id}",
                extra={
                    "duration_seconds": (
                        (datetime.now(timezone.utc) - job.last_run).total_seconds()
                    ),
                },
            )

        except Exception as e:
            self._logger.error(
                f"Job error: {job_id}",
                exc_info=True,
                extra={"error": str(e)},
            )

        finally:
            job.is_running = False

    def trigger_job(self, job_id: str) -> None:
        """Manually trigger a job immediately."""
        if job_id not in self._jobs:
            self._logger.warning(f"Job not found: {job_id}")
            return

        job.next_run = datetime.now(timezone.utc)
        self._logger.info(f"Job triggered manually: {job_id}")


# Global scheduler singleton
_scheduler: Optional[ScanScheduler] = None


def get_scheduler(cio_instance=None) -> ScanScheduler:
    """Get or create the global scan scheduler singleton."""
    global _scheduler
    if _scheduler is None:
        _scheduler = ScanScheduler(cio_instance)
    return _scheduler


def reset_scheduler() -> None:
    """Reset the scheduler (mainly for testing)."""
    global _scheduler
    _scheduler = None
