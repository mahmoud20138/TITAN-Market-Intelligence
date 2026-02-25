"""
TITAN MARKET INTELLIGENCE - Email Notifier
Send alerts via email (SMTP).
"""

import logging
import aiosmtplib
from typing import Optional, Dict, Any, List
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime


class EmailNotifier:
    """
    Email notification service.

    Sends alerts via SMTP.
    """

    def __init__(
        self,
        smtp_host: str = None,
        smtp_port: int = 587,
        smtp_user: str = None,
        smtp_password: str = None,
        from_email: str = None,
        to_emails: List[str] = None,
        config: dict = None
    ):
        self.smtp_host = smtp_host or "smtp.gmail.com"
        self.smtp_port = smtp_port
        self.smtp_user = smtp_user or ""
        self.smtp_password = smtp_password or ""
        self.from_email = from_email or smtp_user
        self.to_emails = to_emails or []
        self.config = config or {}
        self.logger = logging.getLogger("email_notifier")

    async def send_email(
        self,
        subject: str,
        body: str,
        html_body: str = None,
        to_emails: List[str] = None
    ) -> bool:
        """
        Send an email.

        Args:
            subject: Email subject
            body: Plain text body
            html_body: HTML body (optional)
            to_emails: Recipients (uses default if not provided)

        Returns:
            True if sent successfully
        """
        recipients = to_emails or self.to_emails

        if not recipients:
            self.logger.warning("No email recipients configured")
            return False

        if not self.smtp_host or not self.smtp_user:
            self.logger.warning("Email not configured - skipping notification")
            return False

        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = self.from_email
        message["To"] = ", ".join(recipients)

        # Add plain text part
        message.attach(MIMEText(body, "plain"))

        # Add HTML part if provided
        if html_body:
            message.attach(MIMEText(html_body, "html"))

        try:
            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_user,
                password=self.smtp_password,
                start_tls=True,
            )

            self.logger.info(f"Email sent to {len(recipients)} recipients")
            return True

        except Exception as e:
            self.logger.error(f"Email send error: {e}")
            return False

    async def send_recommendation(self, rec: Dict[str, Any]) -> bool:
        """
        Send a recommendation alert via email.

        Args:
            rec: Recommendation dictionary

        Returns:
            True if sent successfully
        """
        symbol = rec.get("symbol", "N/A")
        direction = rec.get("recommendaton", "N/A")
        conviction = rec.get("conviction_stars", 1)
        confidence = rec.get("confidence_pct", 0)

        subject = f"[TITAN] {symbol} - {direction} ({conviction} Stars)"

        # Plain text body
        body = f"""
TITAN MARKET INTELLIGENCE - New Recommendation

Symbol: {symbol}
Direction: {direction}
Conviction: {"⭐" * conviction}
Confidence: {confidence}%

Time Horizon: {rec.get('time_horizon', 'N/A')}
Analyst Agreement: {rec.get('analyst_agreement', 'N/A')}

Targets: {', '.join(str(t) for t in rec.get('key_targets', []))}
Invalidation: {rec.get('key_invalidation', 'N/A')}

Generated: {rec.get('timestamp', 'N/A')}
"""

        # HTML body
        html = f"""
<html>
<body style="font-family: Arial, sans-serif;">
<h2>TITAN MARKET INTELLIGENCE</h2>
<h3>Symbol: {symbol}</h3>
<table style="border-collapse: collapse;">
<tr><td><b>Direction:</b></td><td>{direction}</td></tr>
<tr><td><b>Conviction:</b></td><td>{"⭐" * conviction}</td></tr>
<tr><td><b>Confidence:</b></td><td>{confidence}%</td></tr>
<tr><td><b>Time Horizon:</b></td><td>{rec.get('time_horizon', 'N/A')}</td></tr>
<tr><td><b>Agreement:</b></td><td>{rec.get('analyst_agreement', 'N/A')}</td></tr>
</table>
<p><i>Generated: {rec.get('timestamp', 'N/A')}</i></p>
</body>
</html>
"""

        return await self.send_email(subject, body, html)

    async def send_system_alert(
        self,
        level: str,
        title: str,
        message: str
    ) -> bool:
        """
        Send a system alert via email.

        Args:
            level: Alert level (INFO, WARNING, ERROR)
            title: Alert title
            message: Alert message

        Returns:
            True if sent successfully
        """
        subject = f"[TITAN] {level}: {title}"

        body = f"""
TITAN SYSTEM ALERT

Level: {level}
Title: {title}

Message:
{message}

Timestamp: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC
"""

        return await self.send_email(subject, body)


# Singleton
_email_notifier: Optional[EmailNotifier] = None


def get_email_notifier(config: dict = None) -> EmailNotifier:
    """Get Email notifier singleton."""
    global _email_notifier
    if _email_notifier is None:
        _email_notifier = EmailNotifier(config=config)
    return _email_notifier
