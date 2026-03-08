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

    Senior analysts only implement:
        - analyst_id property
        - analyst_name property
        - _get_sub_agents() — return list of sub-agent instances
        - _synthesize() — combine sub-agent outputs into verdict
    """

    def __init__(self):
        self._analyst_id = self.analyst_id
        self._analyst_name = self.analyst_name
        self.logger = logging.getLogger(f"analyst.{self._analyst_id}")

    @staticmethod
    def _get(obj, key: str, default=None):
        """Universal field getter — works on dicts, SimpleNamespace, and Pydantic models."""
        if obj is None:
            return default
        if isinstance(obj, dict):
            return obj.get(key, default)
        return getattr(obj, key, default)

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

        def _short_name(agent_id: str) -> str:
            """Extract short name from agent_id.
            e.g. '1.1_order_block_detector' -> 'order_block_detector'
            """
            import re
            # Strip leading number prefix like "1.1_", "2.3_", "10.4_"
            return re.sub(r'^\d+\.\d+_', '', agent_id)

        # Prepare inputs for each sub-agent
        tasks = {}
        agent_id_map = {}  # short_name -> full agent_id
        for agent in sub_agents:
            short = _short_name(agent.agent_id)
            input_data = self._prepare_input(agent, symbol, market_data, context)
            tasks[short] = asyncio.to_thread(agent.analyze, input_data)
            agent_id_map[short] = agent.agent_id

        # Run all sub-agents concurrently
        results = {}
        agent_health = {}

        for short_name, task in tasks.items():
            full_id = agent_id_map[short_name]
            try:
                result = await asyncio.wait_for(task, timeout=10.0)
                results[short_name] = result
                agent_health[short_name] = "OK" if result else "FAILED"
            except asyncio.TimeoutError:
                results[short_name] = None
                agent_health[short_name] = "TIMEOUT"
                self.logger.warning(
                    f"Sub-agent {full_id} timed out after 10s"
                )
            except Exception as e:
                results[short_name] = None
                agent_health[short_name] = "ERROR"
                self.logger.error(
                    f"Sub-agent {full_id} error: {e}",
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
        """
        from models import SubAgentInput
        from models.market_data import MarketData
        from models.market_context import MarketContext
        from datetime import datetime, timezone
        import inspect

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

        # Build base SubAgentInput
        base_input_dict = {
            "symbol": symbol,
            "market_data": market_data,
            "context": context,
        }

        # Merge additional fields from agent's custom Input type if defined
        sig = inspect.signature(agent._analyze)
        if len(sig.parameters) > 1:
            # Sub-agent has custom input type with additional fields
            input_cls = sig.parameters[1].annotation
            # Build input with fields from custom input type
            # First check if this is a SubAgentInput subclass (has base fields)
            # If not, we need to add the base fields from market_data/context
            custom_input = input_cls(
                symbol=symbol,
                market_data=market_data,
                context=context,
            )
            # Get custom fields directly from the input class's model schema
            # Pydantic v2 uses __fields__ which contains all model field definitions
            base_fields = {"symbol", "market_data", "context"}
            is_subagent_input = hasattr(input_cls, '__bases__') and SubAgentInput in input_cls.__bases__

            if is_subagent_input:
                # It inherits SubAgentInput - get custom fields from __fields__
                if hasattr(input_cls, '__fields__'):
                    custom_input_dict = {k: getattr(custom_input, k) for k in input_cls.__fields__
                                                 if k not in base_fields}
                else:
                    # Fallback: get custom fields from model_dump and filter
                    custom_input_dict = {k: v for k, v in custom_input.model_dump().items() if k not in base_fields}
            else:
                # Custom input extends BaseModel directly (e.g., CentralBankInput)
                # It needs the base fields - add them from market_data/context
                custom_input_dict = {"symbol": symbol, "market_data": market_data, "context": context}
                if hasattr(input_cls, '__fields__'):
                    for field in input_cls.__fields__:
                        if hasattr(custom_input, field):
                            custom_input_dict[field] = getattr(custom_input, field)
            # Add custom fields to base input dict
            base_input_dict.update(custom_input_dict)

        return SubAgentInput(**base_input_dict)
