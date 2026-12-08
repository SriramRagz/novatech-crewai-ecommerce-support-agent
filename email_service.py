
import os
import ssl
import smtplib

from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv


# Load environment variables from the project .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


# Gmail SMTP configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
SMTP_TIMEOUT = 20


def send_escalation_email(
    customer_id: str,
    issue_summary: str,
    customer_email: str = "Not provided"
) -> dict:
    """
    Send a customer support escalation email using Gmail SMTP.

    Returns a dictionary indicating success or failure.
    """

    # Validate input
    if not customer_id or not customer_id.strip():
        return {
            "success": False,
            "message": "Customer ID is required."
        }

    if not issue_summary or not issue_summary.strip():
        return {
            "success": False,
            "message": "Issue summary is required."
        }

    # Read credentials from .env
    gmail_user = os.getenv("GMAIL_USER")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")
    support_email = os.getenv("SUPPORT_ESCALATION_EMAIL")

    # Validate email configuration
    missing_settings = []

    if not gmail_user:
        missing_settings.append("GMAIL_USER")

    if not gmail_password:
        missing_settings.append("GMAIL_APP_PASSWORD")

    if not support_email:
        missing_settings.append("SUPPORT_ESCALATION_EMAIL")

    if missing_settings:
        return {
            "success": False,
            "message": (
                "Missing email configuration: "
                + ", ".join(missing_settings)
            )
        }

    # Create email
    message = EmailMessage()

    message["Subject"] = (
        f"NovaTech Customer Support Escalation - {customer_id}"
    )

    message["From"] = gmail_user
    message["To"] = support_email

    message.set_content(
        f"""
NovaTech Customer Support Escalation

Customer ID: {customer_id}

Customer Email: {customer_email}

Issue Summary:
{issue_summary}

Action Required:
Please review this issue and contact the customer
through the appropriate support channel.

This is an automated notification from the
NovaTech Ecommerce Customer Support Agent.
"""
    )

    # Send email through Gmail SMTP
    try:
        ssl_context = ssl.create_default_context()

        with smtplib.SMTP_SSL(
            SMTP_SERVER,
            SMTP_PORT,
            context=ssl_context,
            timeout=SMTP_TIMEOUT
        ) as server:

            server.login(gmail_user, gmail_password)
            server.send_message(message)

        return {
            "success": True,
            "message": (
                "Escalation email successfully sent "
                "to the NovaTech support team."
            ),
            "recipient": support_email,
            "customer_id": customer_id
        }

    except (smtplib.SMTPException, OSError) as error:
        return {
            "success": False,
            "message": (
                "Unable to send escalation email. "
                f"Error: {type(error).__name__}: {error}"
            )
        }
