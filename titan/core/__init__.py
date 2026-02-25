"""
TITAN MARKET INTELLIGENCE - Core Framework
Agent framework, event bus, scheduler, and CIO orchestration.
"""

from .constants import *
from .agent_framework import SubAgentBase, SeniorAnalystBase
from .event_bus import EventBus, EventMessage
from .scheduler import ScanScheduler, ScanType

# Lazy import CIO to avoid circular imports
def get_cio_class():
    from .cio import CIO
    return CIO

__all__ = [
    # Constants
    "MIN_ANALYSTS_FOR_RECOMMENDATION",
    "BASE_WEIGHTS",
    # Agent Framework
    "SubAgentBase",
    "SeniorAnalystBase",
    # Event Bus
    "EventBus",
    "EventMessage",
    # Scheduler
    "ScanScheduler",
    "ScanType",
    # CIO (lazy)
    "get_cio_class",
]
