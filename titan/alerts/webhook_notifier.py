"""
TITAN MARKET INTELLIGENCE - Webhook Notifier
Send alerts via HTTP webhooks.
"""

import logging
import aiohttp
import json
from typing import Optional, Dict, Any, List
from datetime import datetime
import hmac
import hashlib


class WebhookNotifier:
    """
    Webhook notification service.

    Sends alerts via HTTP POST to configured endpoints.
    """

    def __init__(self, webhooks: List[Dict[str, str]] = None, config: dict = None):
        """
        Initialize webhook notifier.

        Args:
            webhooks: List of webhook configs with 'url' and optional 'secret'
            config: Additional configuration
        """
        self.webhooks = webhooks or []
        self.config = config or {}
        self.logger = logging.getLogger("webhook_notifier")
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session."""
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=30)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self._session

    async def close(self) -> None:
        """Close the HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()

    async def send_webhook(
        self,
        url: str,
        payload: Dict[str, Any],
        secret: str = None,
        headers: Dict[str, str] = None
    ) -> bool:
        """
        Send a webhook POST request.

        Args:
            url: Webhook URL
            payload: JSON payload
            secret: Optional secret for HMAC signature
            headers: Additional headers

        Returns:
            True if sent successfully
        """
        session = await self._get_session()

        request_headers = {
            "Content-Type": "application/json",
            "User-Agent": "TITAN-Market-Intelligence/1.0",
        }

        # Add custom headers
        if headers:
            request_headers.update(headers)

        # Add HMAC signature if secret provided
        if secret:
            body = json.dumps(payload)
            signature = hmac.new(
                secret.encode(),
                body.encode(),
                hashlib.sha256
            ).hexdigest()
            request_headers["X-TITAN-Signature"] = f"sha256={signature}"

        try:
            async with session.post(
                url,
                json=payload,
                headers=request_headers
            ) as response:
                if response.status in [200, 201, 202, 204]:
                    self.logger.info(f"Webhook sent to {url}")
                    return True
                else:
                    error = await response.text()
                    self.logger.error(f"Webhook error: {response.status} - {error}")
                    return False

        except Exception as e:
            self.logger.error(f"Webhook send error: {e}")
            return False

    async def broadcast(
        self,
        event_type: str,
        data: Dict[str, Any]
    ) -> Dict[str, bool]:
        """
        Broadcast to all configured webhooks.

        Args:
            event_type: Event type (recommendation, system_alert, etc.)
            data: Event data

        Returns:
            Dictionary of webhook URL -> success status
        """
        results = {}

        payload = {
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "data": data,
        }

        for webhook in self.webhooks:
            url = webhook.get("url")
            secret = webhook.get("secret")

            if url:
                success = await self.send_webhook(url, payload, secret)
                results[url] = success

        return results

    async def send_recommendation(self, rec: Dict[str, Any]) -> bool:
        """
        Send a recommendation to all webhooks.

        Args:
            rec: Recommendation dictionary

        Returns:
            True if at least one webhook succeeded
        """
        results = await self.broadcast("recommendation", rec)
        return any(results.values())

    async def send_system_alert(
        self,
        level: str,
        title: str,
        message: str
    ) -> bool:
        """
        Send a system alert to all webhooks.

        Args:
            level: Alert level
            title: Alert title
            message: Alert message

        Returns:
            True if at least one webhook succeeded
        """
        data = {
            "level": level,
            "title": title,
            "message": message,
        }

        results = await self.broadcast("system_alert", data)
        return any(results.values())

    def add_webhook(self, url: str, secret: str = None) -> None:
        """Add a new webhook endpoint."""
        self.webhooks.append({"url": url, "secret": secret})

    def remove_webhook(self, url: str) -> None:
        """Remove a webhook endpoint."""
        self.webhooks = [w for w in self.webhooks if w.get("url") != url]


# Singleton
_webhook_notifier: Optional[WebhookNotifier] = None


def get_webhook_notifier(config: dict = None) -> WebhookNotifier:
    """Get Webhook notifier singleton."""
    global _webhook_notifier
    if _webhook_notifier is None:
        _webhook_notifier = WebhookNotifier(config=config)
    return _webhook_notifier
