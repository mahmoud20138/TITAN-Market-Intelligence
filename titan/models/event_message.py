"""
TITAN MARKET INTELLIGENCE - Event Message Model
Pydantic model for event bus messages.
"""

from typing import Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime, timezone


class EventMessage(BaseModel):
    """
    Event bus message schema.
    """

    message_id: str
    timestamp: str
    source: str  # "ANALYST_X" | "CIO" | "DATA_SERVICE"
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

    @classmethod
    def create(
        cls,
        source: str,
        target: str,
        message_type: str,
        category: str,
        payload: Dict[str, Any],
        priority: str = "NORMAL",
        ttl_seconds: int = 300,
    ) -> "EventMessage":
        """
        Factory method to create a new event message.
        """
        import uuid
        from datetime import datetime, timezone

        return cls(
            message_id=f"MSG-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}",
            timestamp=datetime.now(timezone.utc).isoformat(),
            source=source,
            target=target,
            type=message_type,
            priority=priority,
            category=category,
            payload=payload,
            ttl_seconds=ttl_seconds,
        )
