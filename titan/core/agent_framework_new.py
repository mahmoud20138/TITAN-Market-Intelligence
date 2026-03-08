"""
TITAN MARKET INTELLIGENCE - Agent Framework Base Classes
Abstract base classes for all sub-agents and senior analysts.
"""

import time
import logging
from abc import ABC, abstractmethod
from typing import TypeVar, Generic, Type
from pydantic import BaseModel


InputT = TypeVar("InputT", bound=BaseModel)
OutputT = TypeVar("OutputT", bound=BaseModel)


class SubAgentBase(ABC, Generic[InputT, OutputT]):
    """
    Base class for all sub-agents.

    Provides automatic:
        - Structured logging
        - Timing measurement
        - Error handling wrapper
        - Health check
        - Input/output validation (via Pydantic)

    Sub-agents only implement:
        - agent_id property
        - _analyze() method (the actual logic)
    """

    def __init__(self, config: dict = None):
        self._agent_id = self.agent_id  # Cache for performance
        self.config = config or {}
        self.logger = logging.getLogger(f"sub_agent.{self._agent_id}")
        self._last_run_time_ms: int = 0
        self._last_run_success: bool = True
        self._error_count: int = 0
        self._total_runs: int = 0

    @property
    @abstractmethod
    def agent_id(self) -> str:
        """
        Unique agent identifier.
        Format: "{analyst_number}.{sub_agent_number}_{name}"
        Example: "1.1_order_block_detector"
        """
        ...

    @abstractmethod
    def _analyze(self, input_data: InputT) -> OutputT:
        """
        THE ONLY METHOD SUB-AGENTS IMPLEMENT.

        Takes typed input, returns typed output.
        Must be pure computation — no side effects.
        Must not catch exceptions (base class handles that).
        """
        ...

    def analyze(self, input_data: InputT) -> OutputT | None:
        """
        PUBLIC METHOD — called by senior analyst.

        Wraps _analyze with timing, logging, error handling.
        DO NOT OVERRIDE THIS.
        """
        self._total_runs += 1
        start = time.perf_counter()

        try:
            # Pydantic validates input automatically
            result = self._analyze(input_data)

            self._last_run_time_ms = int((time.perf_counter() - start) * 1000)
            self._last_run_success = True

            self.logger.info(
                "analysis_complete",
                extra={
                    "agent_id": self._agent_id,
                    "duration_ms": self._last_run_time_ms,
                    "total_runs": self._total_runs,
                },
            )
            return result

        except Exception as e:
            self._last_run_time_ms = int((time.perf_counter() - start) * 1000)
            self._last_run_success = False
            self._error_count += 1

            self.logger.error(
                "analysis_failed",
                exc_info=True,
                extra={
                    "agent_id": self._agent_id,
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                    "duration_ms": self._last_run_time_ms,
                    "error_count": self._error_count,
                    "total_runs": self._total_runs,
                },
            )
            return None

    def health_check(self) -> dict:
        """
        Standard health check — never override.
        """
        error_rate = (
            self._error_count / self._total_runs
            if self._total_runs > 0
            else 0
        )

        return {
            "agent_id": self._agent_id,
            "status": "HEALTHY" if self._last_run_success else "DEGRADED",
            "last_run_ms": self._last_run_time_ms,
            "error_count": self._error_count,
            "total_runs": self._total_runs,
            "error_rate": error_rate,
        }


class SeniorAnalystBase(ABC):
    """
    Base class for all senior analysts.

    Provides:
        - Parallel sub-agent execution
        - Graceful handling of failed sub-agents
        - Automatic health aggregation
        - Standard report format
        - Input preparation for sub-agents

    Senior analysts only implement:
        - analyst_id property
        - analyst_name property
        - _get_sub_agents() — return list of sub-agent instances
        - _synthesize() — combine sub-agent outputs into verdict
    """

    def __init__(self):
        self._analyst_id = self.analyst_id  # Cache for performance
        self._analyst_name = self.analyst_name
        self.logger = logging.getLogger(f"analyst.{self._analyst_id}")

    @property
    @abstractmethod
    def analyst_id(self) -> str:
        """Analyst identifier: 1-10"""
        ...

    @property
    @abstractmethod
    def analyst_name(self) -> str:
        """Analyst display name"""
        ...

    @abstractmethod
    def _get_sub_agents(self) -> list[SubAgentBase]:
        """Return list of sub-agent instances."""
        ...

    @abstractmethod
    def _synthesize(self, sub_outputs: dict[str, any]) -> "AnalystReport":
        """
        Combine sub-agent outputs into single AnalystReport.

        Must handle None values from failed sub-agents gracefully.
        """
        ...

    @staticmethod
    def _get(obj, key: str, default=None):
        """Universal field getter — works on dicts, SimpleNamespace, and Pydantic models."""
        if obj is None:
            return default
        if isinstance(obj, dict):
            return obj.get(key, default)
        return getattr(obj, key, default)

    async def run_analysis(
        self,
        symbol: str,
        market_data: "MarketData",
        context: "MarketContext"
    ) -> "AnalystReport":
        """
        Run all sub-agents in parallel, collect results,
        handle failures gracefully, then call _synthesize.

        DO NOT OVERRIDE.
        """
        import asyncio

        sub_agents = self._get_sub_agents()

        # Prepare inputs for each sub-agent
        tasks = {}

        for agent in sub_agents:
            input_data = self._prepare_input(agent, symbol, market_data, context)
            tasks[agent.agent_id] = asyncio.to_thread(agent.analyze, input_data)

        # Run all sub-agents concurrently
        results = {}
        agent_health = {}

        for agent_id, task in tasks.items():
            try:
                result = await asyncio.wait_for(task, timeout=10.0)
                results[agent_id] = result
                agent_health[agent_id] = "OK" if result else "FAILED"
            except asyncio.TimeoutError:
                results[agent_id] = None
                agent_health[agent_id] = "TIMEOUT"
                self.logger.warning(
                    f"Sub-agent {agent_id} timed out after 10s"
                )
            except Exception as e:
                results[agent_id] = None
                agent_health[agent_id] = "ERROR"
                self.logger.error(
                    f"Sub-agent {agent_id} error: {e}",
                    exc_info=True
                )

        # Count healthy sub-agents
        healthy = sum(1 for v in results.values() if v is not None)
        total = len(sub_agents)

        # Synthesize (even with partial results)
        report = self._synthesize(results)
        report.sub_agent_health = agent_health
        report.sub_agent_coverage = f"{healthy}/{total}"

        # Auto-reduce confidence if sub-agents failed
        if healthy < total:
            from core.constants import COLD_ANALYST_WEIGHT_PENALTY
            penalty = (total - healthy) / total * 0.2  # up to 20% penalty
            report.confidence = max(0.1, report.confidence - penalty)
            self.logger.warning(
                f"Sub-agent coverage {healthy}/{total}, "
                f"confidence reduced by {penalty:.2%}"
            )

        return report

    def _prepare_input(
        self,
        agent: SubAgentBase,
        symbol: str,
        market_data: "MarketData",
        context: "MarketContext"
    ):
        """
        Prepare input data for a sub-agent.

        Override this method if analyst needs custom input preparation.
        IMPORTANT: Skip custom input types that don't extend SubAgentInput.
        These have their own field requirements and will fail when wrapped.
        """
        from models import SubAgentInput
        from models.market_data import MarketData
        from models.market_context import MarketContext
        from datetime import datetime, timezone

        # Provide default market data if none available (simulated mode)
        if market_data is None:
            market_data = MarketData(
                symbol=symbol,
                timestamp=datetime.now(timezone.utc).isoformat(),
                current_price=0.0,
            )

        if context is None:
            context = MarketContext(
                symbol=symbol,
                timestamp_utc=datetime.now(timezone.utc).isoformat(),
            )

        # Build base SubAgentInput - only add fields from SubAgentInput subclasses
        base_input_dict = {
            "symbol": symbol,
            "market_data": market_data,
            "context": context,
        }

        # Check if the input type inherits from SubAgentInput
        # If yes, we can merge additional fields using __fields__
        # If no, it's a custom input type - just pass it as-is
        import inspect

        sig = inspect.signature(agent._analyze)
        if len(sig.parameters) > 1:
            input_cls = sig.parameters[1].annotation

            # Check if it extends SubAgentInput
            is_subagent_input = hasattr(input_cls, '__bases__') and SubAgentInput in input_cls.__bases__

            if is_subagent_input:
                # SubAgentInput subclass - merge custom fields using __fields__
                custom_input = input_cls(
                    symbol=symbol,
                    market_data=market_data,
                    context=context,
                )
                # Get custom fields
                base_fields = {"symbol", "market_data", "context"}
                if hasattr(input_cls, '__fields__'):
                    custom_input_dict.update(
                        {k: getattr(custom_input, k) for k in input_cls.__fields__
                        if k not in base_fields}
                # Update base input with merged fields
                base_input_dict.update(custom_input_dict)
            else:
                # Custom input type - return as SubAgentInput
                # It will be processed by sub-agent directly
                return SubAgentInput(
                    symbol=symbol,
                    market_data=market_data,
                    context=context,
                )

        return SubAgentInput(**base_input_dict)
