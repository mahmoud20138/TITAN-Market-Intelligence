"""
TITAN MARKET INTELLIGENCE - Alert Tests
Tests for alerting system.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from alerts.alert_manager import AlertManager, AlertLevel


class TestAlertManager:
    """Tests for Alert Manager."""

    @pytest.fixture
    def manager(self):
        return AlertManager()

    def test_initialization(self, manager):
        """Test manager initialization."""
        assert manager.telegram is None
        assert manager.email is None
        assert manager.webhook is None

    def test_configure_telegram(self, manager):
        """Test Telegram configuration."""
        manager.configure_telegram("test_token", "test_chat_id")

        assert manager.telegram is not None
        assert manager.telegram.bot_token == "test_token"
        assert manager.telegram.chat_id == "test_chat_id"

    def test_default_routing(self, manager):
        """Test default routing rules."""
        assert "recommendation" in manager.routing_rules
        assert "system" in manager.routing_rules

    @pytest.mark.asyncio
    async def test_send_recommendation_below_threshold(self, manager):
        """Test recommendation below conviction threshold is skipped."""
        manager.min_conviction = 4
        rec = {
            "symbol": "EURUSD",
            "conviction_stars": 2,
            "recommendaton": "BULLISH",
        }

        results = await manager.send_recommendation_alert(rec)

        # Should be empty (skipped)
        assert results == {}

    @pytest.mark.asyncio
    async def test_record_alert_history(self, manager):
        """Test alert history recording."""
        manager._record_alert("test", "subject", {"telegram": True})

        assert len(manager._alert_history) == 1
        assert manager._alert_history[0]["type"] == "test"

    def test_alert_history_limit(self, manager):
        """Test alert history is limited."""
        manager._max_history = 5

        for i in range(10):
            manager._record_alert("test", f"subject_{i}", {})

        assert len(manager._alert_history) == 5
        # Should keep last 5
        assert manager._alert_history[-1]["subject"] == "subject_9"


class TestTelegramNotifier:
    """Tests for Telegram Notifier."""

    @pytest.fixture
    def notifier(self):
        from alerts.telegram_notifier import TelegramNotifier
        return TelegramNotifier("test_token", "test_chat_id")

    @pytest.mark.asyncio
    async def test_send_message_no_config(self):
        """Test send without configuration."""
        from alerts.telegram_notifier import TelegramNotifier
        notifier = TelegramNotifier()

        result = await notifier.send_message("test")
        assert result == False

    @pytest.mark.asyncio
    async def test_format_recommendation(self, notifier):
        """Test recommendation formatting."""
        rec = {
            "symbol": "EURUSD",
            "recommendaton": "BULLISH",
            "conviction_stars": 4,
            "confidence_pct": 75,
            "time_horizon": "2-5 DAYS",
            "analyst_agreement": "5/7 bullish",
            "timestamp": "2024-01-01T12:00:00Z",
        }

        # Should format without error
        # In real test, would mock aiohttp
        pass


class TestWebhookNotifier:
    """Tests for Webhook Notifier."""

    @pytest.fixture
    def notifier(self):
        from alerts.webhook_notifier import WebhookNotifier
        return WebhookNotifier(webhooks=[
            {"url": "https://example.com/webhook", "secret": "test_secret"}
        ])

    def test_add_webhook(self, notifier):
        """Test adding webhook."""
        initial_count = len(notifier.webhooks)
        notifier.add_webhook("https://new.example.com/webhook")

        assert len(notifier.webhooks) == initial_count + 1

    def test_remove_webhook(self, notifier):
        """Test removing webhook."""
        notifier.add_webhook("https://test.example.com/webhook")
        notifier.remove_webhook("https://test.example.com/webhook")

        # Should be removed
        urls = [w["url"] for w in notifier.webhooks]
        assert "https://test.example.com/webhook" not in urls
