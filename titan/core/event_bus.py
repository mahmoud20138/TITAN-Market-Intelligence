"""
TITAN MARKET INTELLIGENCE - Event Bus
Async pub/sub inter-agent communication system.
"""

import asyncio
import json
import uuid
import logging
from datetime import datetime, timezone, timedelta
from typing import Callable, Dict, Set, Optional, Any
from pydantic import BaseModel


class EventMessage(BaseModel):
    """
    Event bus message schema.
    """

    message_id: str
    timestamp: str
    source: str
    target: str  # "ALL" or specific agent ID
    type: str  # "COMMAND" | "REQUEST" | "RESPONSE" | "ALERT" | "DATA"
    priority: str  # "LOW" | "NORMAL" | "HIGH" | "CRITICAL"
    category: str
    payload: Dict[str, Any]
    ttl_seconds: int = 300

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }


class EventBus:
    """
    Async pub/sub event bus for inter-agent communication.

    Features:
        - Topic-based routing
        - Message filtering by target
        - TTL (time-to-live) for message expiration
        - Async publish/subscribe
    """

    def __init__(self):
        self._subscribers: Dict[str, Set[Callable]] = {}
        self._message_history: Dict[str, tuple[EventMessage, datetime]] = {}
        self._lock = asyncio.Lock()
        self.logger = logging.getLogger("event_bus")

    async def publish(self, message: EventMessage) -> None:
        """
        Publish a message to the event bus.
        """
        async with self._lock:
            self._expire_messages()

            self.logger.debug(
                "message_published",
                extra={
                    "message_id": message.message_id,
                    "source": message.source,
                    "target": message.target,
                    "type": message.type,
                    "category": message.category,
                },
            )

            # Store message for history/audit
            self._message_history[message.message_id] = (
                message,
                datetime.now(timezone.utc),
            )

            # Route message to subscribers
            if message.target == "ALL":
                # Broadcast to all subscribers
                for subscribers in self._subscribers.values():
                    for callback in subscribers:
                        asyncio.create_task(self._call_callback(callback, message))
            else:
                # Targeted delivery
                if message.target in self._subscribers:
                    for callback in self._subscribers[message.target]:
                        asyncio.create_task(self._call_callback(callback, message))

    async def _call_callback(
        self,
        callback: Callable,
        message: EventMessage
    ) -> None:
        """Execute callback with error handling."""
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(message)
            else:
                callback(message)
        except Exception as e:
            self.logger.error(
                f"Callback error for message {message.message_id}",
                exc_info=True,
                extra={"error": str(e)},
            )

    async def subscribe(
        self,
        topic: str,
        callback: Callable,
        agent_id: Optional[str] = None
    ) -> str:
        """
        Subscribe to a topic.

        Returns subscription ID for unsubscribing.
        """
        async with self._lock:
            if topic not in self._subscribers:
                self._subscribers[topic] = set()

            self._subscribers[topic].add(callback)

            self.logger.debug(
                "subscription_added",
                extra={
                    "topic": topic,
                    "subscriber_agent": agent_id,
                    "total_subscribers": len(self._subscribers[topic]),
                },
            )

        return f"{topic}_{len(self._subscribers[topic])}"

    async def unsubscribe(
        self,
        subscription_id: str
    ) -> None:
        """Unsubscribe from a topic."""
        # Parse subscription_id to get topic
        topic = "_".join(subscription_id.split("_")[:-1])

        async with self._lock:
            if topic in self._subscribers:
                # For simplicity, clear all callbacks for this topic
                # In production, maintain per-callback IDs
                self._subscribers[topic].clear()

            self.logger.debug(
                "subscription_removed",
                extra={"subscription_id": subscription_id},
            )

    def _expire_messages(self) -> None:
        """Remove expired messages from history."""
        now = datetime.now(timezone.utc)
        expired = []

        for msg_id, (msg, timestamp) in self._message_history.items():
            age = (now - timestamp).total_seconds()
            if age > msg.ttl_seconds:
                expired.append(msg_id)

        for msg_id in expired:
            del self._message_history[msg_id]

        if expired:
            self.logger.debug(f"Expired {len(expired)} messages from history")

    def get_message_history(
        self,
        limit: int = 100
    ) -> list[EventMessage]:
        """
        Get recent message history for auditing.
        """
        with self._lock:
            # Sort by timestamp, newest first
            sorted_messages = sorted(
                self._message_history.values(),
                key=lambda x: x[1],
                reverse=True,
            )
            return [msg for msg, _ in sorted_messages[:limit]]

    async def shutdown(self) -> None:
        """Clean shutdown - cancel all pending tasks."""
        async with self._lock:
            self._subscribers.clear()
            self._message_history.clear()
            self.logger.info("Event bus shutdown")


# Global event bus singleton
_event_bus: Optional[EventBus] = None


async def get_event_bus() -> EventBus:
    """Get or create the global event bus singleton."""
    global _event_bus
    if _event_bus is None:
        _event_bus = EventBus()
    return _event_bus


def reset_event_bus() -> None:
    """Reset the event bus (mainly for testing)."""
    global _event_bus
    _event_bus = None
