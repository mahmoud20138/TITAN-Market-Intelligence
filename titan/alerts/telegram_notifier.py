"""
TITAN MARKET INTELLIGENCE - Telegram Notifier
Send alerts via Telegram Bot API.
"""

import logging
import aiohttp
from typing import Optional, Dict, Any
from datetime import datetime


class TelegramNotifier:
    """
    Telegram notification service.

    Sends alerts via Telegram Bot API.
    """

    API_URL = "https://api.telegram.org/bot{token}/sendMessage"

    def __init__(self, bot_token: str = None, chat_id: str = None, config: dict = None):
        self.bot_token = bot_token or ""
        self.chat_id = chat_id or ""
        self.config = config or {}
        self.logger = logging.getLogger("telegram_notifier")
        self._session: Optional[aiohttp.ClientSession] = None

        # Rate limiting
        self._last_sent = None
        self._min_interval = 1  # Minimum seconds between messages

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

    async def send_message(
        self,
        text: str,
        parse_mode: str = "HTML",
        disable_notification: bool = False
    ) -> bool:
        """
        Send a message to Telegram.

        Args:
            text: Message text (supports HTML formatting)
            parse_mode: Parse mode (HTML, Markdown)
            disable_notification: Silent notification

        Returns:
            True if sent successfully
        """
        if not self.bot_token or not self.chat_id:
            self.logger.warning("Telegram not configured - skipping notification")
            return False

        session = await self._get_session()
        url = self.API_URL.format(token=self.bot_token)

        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_notification": disable_notification,
        }

        try:
            async with session.post(url, json=payload) as response:
                if response.status == 200:
                    self._last_sent = datetime.utcnow()
                    self.logger.info("Telegram message sent successfully")
                    return True
                else:
                    error = await response.text()
                    self.logger.error(f"Telegram error: {response.status} - {error}")
                    return False

        except Exception as e:
            self.logger.error(f"Telegram send error: {e}")
            return False

    async def send_recommendation(self, rec: Dict[str, Any]) -> bool:
        """
        Send a recommendation alert.

        Args:
            rec: Recommendation dictionary

        Returns:
            True if sent successfully
        """
        # Format recommendation as HTML message
        verdict_emoji = {
            "STRONG_BULLISH": "🟢🟢",
            "BULLISH": "🟢",
            "LEAN_BULLISH": "🟡",
            "NEUTRAL": "⚪",
            "LEAN_BEARISH": "🟠",
            "BEARISH": "🔴",
            "STRONG_BEARISH": "🔴🔴",
        }

        stars = "⭐" * rec.get("conviction_stars", 1)
        emoji = verdict_emoji.get(rec.get("recommendaton", ""), "⚪")

        text = f"""
<b>TITAN Signal Alert</b>

{emoji} <b>{rec.get('symbol', 'N/A')}</b>
<b>Direction:</b> {rec.get('recommendaton', 'N/A')}
<b>Conviction:</b> {stars}
<b>Confidence:</b> {rec.get('confidence_pct', 0)}%

<b>Time Horizon:</b> {rec.get('time_horizon', 'N/A')}
<b>Agreement:</b> {rec.get('analyst_agreement', 'N/A')}

<i>Generated: {rec.get('timestamp', 'N/A')}</i>
"""
        return await self.send_message(text)

    async def send_system_alert(
        self,
        level: str,
        title: str,
        message: str
    ) -> bool:
        """
        Send a system alert.

        Args:
            level: Alert level (INFO, WARNING, ERROR)
            title: Alert title
            message: Alert message

        Returns:
            True if sent successfully
        """
        level_emoji = {
            "INFO": "ℹ️",
            "WARNING": "⚠️",
            "ERROR": "🚨",
            "SUCCESS": "✅",
        }

        emoji = level_emoji.get(level, "ℹ️")

        text = f"""
<b>{emoji} {title}</b>

{message}

<i>{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC</i>
"""
        return await self.send_message(text)


# Singleton
_telegram_notifier: Optional[TelegramNotifier] = None


def get_telegram_notifier(
    bot_token: str = None,
    chat_id: str = None,
    config: dict = None
) -> TelegramNotifier:
    """Get Telegram notifier singleton."""
    global _telegram_notifier
    if _telegram_notifier is None:
        _telegram_notifier = TelegramNotifier(bot_token, chat_id, config)
    return _telegram_notifier
