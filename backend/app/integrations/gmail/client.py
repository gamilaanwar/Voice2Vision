"""
Sends email via Gmail SMTP using an App Password. In DEMO_MODE, sending is
simulated and clearly labeled as such rather than making a real external call.
"""
import logging
import smtplib
from email.mime.text import MIMEText
from typing import Optional

from app.config import get_settings

logger = logging.getLogger("voice2vision.gmail")

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465


class GmailNotConnectedError(Exception):
    pass


class GmailSendError(Exception):
    pass


def send_email(to: str, subject: str, body: str, cc: Optional[str] = None) -> dict:
    """
    Sends a real email through Gmail SMTP using an App Password, UNLESS
    settings.demo_mode is true, in which case the send is simulated and
    clearly labeled. Returns a dict describing the result.
    """
    settings = get_settings()

    if settings.demo_mode:
        logger.info("[DEMO MODE] Simulated Gmail send to %s: %s", to, subject)
        return {"simulated": True, "message_id": "demo-simulated-message-id", "provider": "gmail"}

    if not settings.gmail_address or not settings.gmail_app_password:
        raise GmailNotConnectedError(
            "Gmail is not connected. Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in backend/.env."
        )

    message = MIMEText(body)
    message["From"] = settings.gmail_address
    message["To"] = to
    message["Subject"] = subject

    recipients = [addr.strip() for addr in to.split(",") if addr.strip()]
    if cc:
        message["Cc"] = cc
        recipients += [addr.strip() for addr in cc.split(",") if addr.strip()]

    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=15) as server:
            server.login(settings.gmail_address, settings.gmail_app_password)
            server.sendmail(settings.gmail_address, recipients, message.as_string())
    except smtplib.SMTPException as e:
        raise GmailSendError(f"Gmail SMTP error: {e}") from e

    return {"simulated": False, "message_id": None, "provider": "gmail"}
