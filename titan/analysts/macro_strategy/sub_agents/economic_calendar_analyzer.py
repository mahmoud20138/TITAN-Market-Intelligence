"""
TITAN MARKET INTELLIGENCE - Economic Calendar Analyzer (Sub-Agent 3.2)
Analyzes upcoming economic events and their market impact potential.
"""

import logging
from typing import Dict, Any, List
from datetime import datetime, timedelta

from core.agent_framework import SubAgentBase
from pydantic import BaseModel


class EconomicEvent(BaseModel):
    """Single economic event."""
    name: str
    currency: str
    impact: str  # "HIGH" | "MEDIUM" | "LOW"
    datetime_utc: str
    forecast: float = None
    previous: float = None
    actual: float = None


class CalendarInput(BaseModel):
    """Input for Economic Calendar Analyzer."""
    symbol: str
    base_currency: str
    quote_currency: str
    events: List[EconomicEvent] = []


class CalendarOutput(BaseModel):
    """Output from Economic Calendar Analyzer."""
    event_risk_level: str  # "HIGH" | "MEDIUM" | "LOW"
    high_impact_count: int
    next_high_impact_event: str = ""
    days_to_next_high_impact: int = 0
    currency_event_asymmetry: float = 0.0  # -1 to 1
    key_events: List[str] = []
    surprise_potential: str = "NEUTRAL"


class EconomicCalendarAnalyzer(SubAgentBase[CalendarInput, CalendarOutput]):
    """
    Sub-Agent 3.2: Economic Calendar Analyzer

    Analyzes upcoming economic events:
        - Impact assessment
        - Currency event asymmetry
        - Surprise potential

    Focus currencies: USD, EUR, GBP, JPY, AUD, CAD, NZD, CHF
    """

    @property
    def agent_id(self) -> str:
        return "3.2_economic_calendar_analyzer"

    def __init__(self, config: dict = None):
        super().__init__()
        self.config = config or {}

        # High impact events
        self.high_impact_events = [
            "Non-Farm Payrolls",
            "CPI",
            "GDP",
            "Interest Rate Decision",
            "FOMC Statement",
            "Retail Sales",
            "PMI",
            "Unemployment Rate",
            "Inflation Rate",
            "Trade Balance",
        ]

        # Medium impact events
        self.medium_impact_events = [
            "Industrial Production",
            "Consumer Confidence",
            "Housing Starts",
            "Building Permits",
            "Durable Goods",
            "Initial Jobless Claims",
        ]

    def _analyze(self, input_data: CalendarInput) -> CalendarOutput:
        """Analyze economic calendar for event risk."""
        base = input_data.base_currency
        quote = input_data.quote_currency
        events = input_data.events

        # Filter events for relevant currencies
        base_events = [e for e in events if e.currency == base]
        quote_events = [e for e in events if e.currency == quote]

        # Count high impact events
        base_high = sum(1 for e in base_events if e.impact == "HIGH")
        quote_high = sum(1 for e in quote_events if e.impact == "HIGH")
        total_high = base_high + quote_high

        # Calculate currency event asymmetry
        total_events = len(base_events) + len(quote_events)
        if total_events > 0:
            asymmetry = (base_high - quote_high) / max(total_events, 1)
        else:
            asymmetry = 0.0

        # Determine risk level
        if total_high >= 3:
            risk_level = "HIGH"
        elif total_high >= 1:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        # Find next high impact event
        next_event = ""
        days_to_next = 7
        key_events = []

        now = datetime.utcnow()
        for event in sorted(events, key=lambda e: e.datetime_utc):
            if event.impact == "HIGH":
                try:
                    event_dt = datetime.fromisoformat(event.datetime_utc.replace("Z", "+00:00"))
                    days = (event_dt - now).days
                    if days >= 0 and days < days_to_next:
                        days_to_next = days
                        next_event = f"{event.name} ({event.currency})"
                except:
                    pass
                key_events.append(f"{event.name} ({event.currency})")

        # Determine surprise potential
        surprise = self._assess_surprise_potential(events)

        return CalendarOutput(
            event_risk_level=risk_level,
            high_impact_count=total_high,
            next_high_impact_event=next_event,
            days_to_next_high_impact=days_to_next,
            currency_event_asymmetry=asymmetry,
            key_events=key_events[:5],  # Top 5
            surprise_potential=surprise,
        )

    def _assess_surprise_potential(self, events: List[EconomicEvent]) -> str:
        """Assess potential for market surprises."""
        if not events:
            return "NEUTRAL"

        # Look for events with large forecast vs previous gaps
        for event in events:
            if event.impact == "HIGH" and event.forecast and event.previous:
                gap_pct = abs(event.forecast - event.previous) / max(abs(event.previous), 0.01)
                if gap_pct > 0.1:  # 10% gap
                    return "HIGH"

        return "NEUTRAL"
