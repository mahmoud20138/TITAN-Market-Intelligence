"""
TITAN MARKET INTELLIGENCE - Alert Manager
Centralized alert management and routing.
"""

import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum

from .telegram_notifier import TelegramNotifier, get_telegram_notifier
from .email_notifier import EmailNotifier, get_email_notifier
from .webhook_notifier import WebhookNotifier, get_webhook_notifier


class AlertLevel(str, Enum):
    """Alert severity levels."""
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"
    SUCCESS = "SUCCESS"


class AlertType(str, Enum):
    """Alert types."""
    RECOMMENDATION = "recommendation"
    SYSTEM = "system"
    PERFORMANCE = "performance"
    HEALTH = "health"


class AlertManager:
    """
    Centralized alert management.

    Routes alerts to appropriate channels based on configuration.
    Supports:
        - Telegram
        - Email
        - Webhooks
        - In-app notifications
    """

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger("alert_manager")

        # Initialize notifiers
        self.telegram: Optional[TelegramNotifier] = None
        self.email: Optional[EmailNotifier] = None
        self.webhook: Optional[WebhookNotifier] = None

        # Alert routing rules
        self.routing_rules = self.config.get("routing", {
            "recommendation": ["telegram", "webhook"],
            "system": ["telegram", "email"],
            "performance": ["email"],
            "health": ["webhook"],
        })

        # Minimum conviction to send alerts
        self.min_conviction = self.config.get("min_conviction", 3)

        # Rate limiting
        self._alert_history: List[Dict[str, Any]] = []
        self._max_history = 100

    def configure_telegram(self, bot_token: str, chat_id: str) -> None:
        """Configure Telegram notifications."""
        self.telegram = TelegramNotifier(bot_token, chat_id)
        self.logger.info("Telegram notifier configured")

    def configure_email(
        self,
        smtp_host: str,
        smtp_port: int,
        smtp_user: str,
        smtp_password: str,
        from_email: str,
        to_emails: List[str]
    ) -> None:
        """Configure email notifications."""
        self.email = EmailNotifier(
            smtp_host=smtp_host,
            smtp_port=smtp_port,
            smtp_user=smtp_user,
            smtp_password=smtp_password,
            from_email=from_email,
            to_emails=to_emails,
        )
        self.logger.info("Email notifier configured")

    def configure_webhooks(self, webhooks: List[Dict[str, str]]) -> None:
        """Configure webhook notifications."""
        self.webhook = WebhookNotifier(webhooks=webhooks)
        self.logger.info(f"Webhook notifier configured with {len(webhooks)} endpoints")

    async def send_recommendation_alert(self, rec: Dict[str, Any]) -> Dict[str, bool]:
        """
        Send recommendation alert to appropriate channels.

        Args:
            rec: Recommendation dictionary

        Returns:
            Dictionary of channel -> success status
        """
        results = {}

        # Check minimum conviction
        conviction = rec.get("conviction_stars", 0)
        if conviction < self.min_conviction:
            self.logger.info(
                f"Skipping alert for {rec.get('symbol')} - "
                f"conviction {conviction} below minimum {self.min_conviction}"
            )
            return results

        # Get routing for recommendations
        channels = self.routing_rules.get("recommendation", [])

        for channel in channels:
            if channel == "telegram" and self.telegram:
                results["telegram"] = await self.telegram.send_recommendation(rec)

            elif channel == "email" and self.email:
                results["email"] = await self.email.send_recommendation(rec)

            elif channel == "webhook" and self.webhook:
                results["webhook"] = await self.webhook.send_recommendation(rec)

        # Record alert
        self._record_alert("recommendation", rec.get("symbol"), results)

        return results

    async def send_system_alert(
        self,
        level: AlertLevel,
        title: str,
        message: str,
        channels: List[str] = None
    ) -> Dict[str, bool]:
        """
        Send system alert.

        Args:
            level: Alert level
            title: Alert title
            message: Alert message
            channels: Override default channels

        Returns:
            Dictionary of channel -> success status
        """
        results = {}

        # Use provided channels or default routing
        if channels is None:
            channels = self.routing_rules.get("system", [])

        for channel in channels:
            if channel == "telegram" and self.telegram:
                results["telegram"] = await self.telegram.send_system_alert(
                    level.value, title, message
                )

            elif channel == "email" and self.email:
                results["email"] = await self.email.send_system_alert(
                    level.value, title, message
                )

            elif channel == "webhook" and self.webhook:
                results["webhook"] = await self.webhook.send_system_alert(
                    level.value, title, message
                )

        # Record alert
        self._record_alert("system", title, results)

        return results

    async def send_health_alert(
        self,
        component: str,
        status: str,
        details: str = None
    ) -> Dict[str, bool]:
        """
        Send health status alert.

        Args:
            component: Component name
            status: Health status (HEALTHY, DEGRADED, DOWN)
            details: Additional details
        """
        level = AlertLevel.ERROR if status == "DOWN" else AlertLevel.WARNING
        title = f"Health Alert: {component}"
        message = f"Status: {status}"
        if details:
            message += f"\n{details}"

        channels = self.routing_rules.get("health", ["webhook"])
        return await self.send_system_alert(level, title, message, channels)

    async def send_performance_alert(
        self,
        metric: str,
        value: float,
        threshold: float,
        details: str = None
    ) -> Dict[str, bool]:
        """
        Send performance alert.

        Args:
            metric: Metric name
            value: Current value
            threshold: Threshold that was exceeded
            details: Additional details
        """
        title = f"Performance Alert: {metric}"
        message = f"Value: {value}\nThreshold: {threshold}"
        if details:
            message += f"\n{details}"

        channels = self.routing_rules.get("performance", ["email"])
        return await self.send_system_alert(AlertLevel.WARNING, title, message, channels)

    def _record_alert(
        self,
        alert_type: str,
        subject: str,
        results: Dict[str, bool]
    ) -> None:
        """Record alert in history."""
        self._alert_history.append({
            "timestamp": datetime.utcnow().isoformat(),
            "type": alert_type,
            "subject": subject,
            "results": results,
        })

        # Trim history
        if len(self._alert_history) > self._max_history:
            self._alert_history = self._alert_history[-self._max_history:]

    def get_alert_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent alert history."""
        return self._alert_history[-limit:]

    async def close(self) -> None:
        """Close all notifier connections."""
        if self.telegram:
            await self.telegram.close()
        if self.webhook:
            await self.webhook.close()


# Singleton
_alert_manager: Optional[AlertManager] = None


def get_alert_manager(config: Dict[str, Any] = None) -> AlertManager:
    """Get Alert Manager singleton."""
    global _alert_manager
    if _alert_manager is None:
        _alert_manager = AlertManager(config)
    return _alert_manager


def configure_alerts(
    telegram_config: Dict[str, str] = None,
    email_config: Dict[str, Any] = None,
    webhook_config: List[Dict[str, str]] = None,
    routing: Dict[str, List[str]] = None,
) -> AlertManager:
    """
    Configure the alert manager with all channels.

    Args:
        telegram_config: {"bot_token": "...", "chat_id": "..."}
        email_config: {"smtp_host": "...", "smtp_port": 587, ...}
        webhook_config: [{"url": "...", "secret": "..."}]
        routing: Alert type -> channels mapping

    Returns:
        Configured AlertManager
    """
    manager = get_alert_manager({"routing": routing} if routing else None)

    if telegram_config:
        manager.configure_telegram(
            telegram_config.get("bot_token"),
            telegram_config.get("chat_id"),
        )

    if email_config:
        manager.configure_email(
            email_config.get("smtp_host"),
            email_config.get("smtp_port", 587),
            email_config.get("smtp_user"),
            email_config.get("smtp_password"),
            email_config.get("from_email"),
            email_config.get("to_emails", []),
        )

    if webhook_config:
        manager.configure_webhooks(webhook_config)

    return manager
