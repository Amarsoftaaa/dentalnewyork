import asyncio
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

import aiosmtplib

from app.config import settings

logger = logging.getLogger(__name__)


async def send_email(to: str, subject: str, html_body: str) -> bool:
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.warning("SMTP not configured — skipping email send. Would have sent to: %s", to)
        logger.info("Subject: %s", subject)
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>"
    msg["To"] = to
    msg.attach(MIMEText(html_body, "html"))

    try:
        await aiosmtplib.send(
            msg,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            start_tls=True,
        )
        logger.info("Email sent to %s", to)
        return True
    except Exception as exc:
        logger.error("Failed to send email to %s: %s", to, exc)
        return False


def _booking_email_html(booking, confirm_url: str, cancel_url: str) -> str:
    date_str = booking.appointment_date.strftime("%A, %B %d, %Y")
    time_str = booking.start_time.strftime("%I:%M %p").lstrip("0")
    return f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f7fb; margin: 0; padding: 0; }}
    .wrapper {{ max-width: 600px; margin: 40px auto; background: #fff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 24px rgba(0,0,0,0.08); }}
    .header {{ background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%); padding: 40px 32px; text-align: center; }}
    .header h1 {{ color: #fff; margin: 0; font-size: 26px; font-weight: 700; }}
    .header p {{ color: rgba(255,255,255,0.85); margin: 8px 0 0; font-size: 14px; }}
    .body {{ padding: 36px 32px; }}
    .greeting {{ font-size: 18px; font-weight: 600; color: #1e293b; margin-bottom: 8px; }}
    .message {{ color: #475569; font-size: 15px; line-height: 1.6; margin-bottom: 28px; }}
    .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px; margin-bottom: 28px; }}
    .card-row {{ display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #e2e8f0; font-size: 14px; }}
    .card-row:last-child {{ border-bottom: none; }}
    .card-label {{ color: #64748b; font-weight: 500; }}
    .card-value {{ color: #0f172a; font-weight: 600; text-align: right; }}
    .btn {{ display: inline-block; padding: 14px 32px; border-radius: 8px; font-size: 15px; font-weight: 600; text-decoration: none; margin: 6px 4px; }}
    .btn-confirm {{ background: #0ea5e9; color: #fff; }}
    .btn-cancel {{ background: #fff; color: #64748b; border: 2px solid #e2e8f0; }}
    .actions {{ text-align: center; margin: 8px 0 24px; }}
    .footer {{ background: #f8fafc; padding: 20px 32px; text-align: center; color: #94a3b8; font-size: 12px; border-top: 1px solid #e2e8f0; }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <h1>&#9728; {settings.CLINIC_NAME}</h1>
      <p>Appointment Request Received</p>
    </div>
    <div class="body">
      <p class="greeting">Hi {booking.patient_name},</p>
      <p class="message">
        Thank you for choosing {settings.CLINIC_NAME}! Your appointment request has been received.
        Please confirm your appointment using the button below.
      </p>
      <div class="card">
        <div class="card-row">
          <span class="card-label">Service</span>
          <span class="card-value">{booking.service.name}</span>
        </div>
        <div class="card-row">
          <span class="card-label">Doctor</span>
          <span class="card-value">{booking.dentist.full_name}</span>
        </div>
        <div class="card-row">
          <span class="card-label">Date</span>
          <span class="card-value">{date_str}</span>
        </div>
        <div class="card-row">
          <span class="card-label">Time</span>
          <span class="card-value">{time_str}</span>
        </div>
        <div class="card-row">
          <span class="card-label">Duration</span>
          <span class="card-value">{booking.service.duration_minutes} minutes</span>
        </div>
      </div>
      <div class="actions">
        <a href="{confirm_url}" class="btn btn-confirm">Confirm Appointment</a>
        <a href="{cancel_url}" class="btn btn-cancel">Cancel Appointment</a>
      </div>
      <p class="message" style="font-size:13px; color:#94a3b8;">
        If you did not make this appointment, you can safely ignore this email or use the cancel link above.
      </p>
    </div>
    <div class="footer">
      {settings.CLINIC_NAME} &bull; {settings.CLINIC_ADDRESS} &bull; {settings.CLINIC_PHONE}
    </div>
  </div>
</body>
</html>
"""


def _cancellation_email_html(booking) -> str:
    date_str = booking.appointment_date.strftime("%A, %B %d, %Y")
    time_str = booking.start_time.strftime("%I:%M %p").lstrip("0")
    return f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f7fb; margin: 0; padding: 0; }}
    .wrapper {{ max-width: 600px; margin: 40px auto; background: #fff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 24px rgba(0,0,0,0.08); }}
    .header {{ background: linear-gradient(135deg, #64748b 0%, #475569 100%); padding: 40px 32px; text-align: center; }}
    .header h1 {{ color: #fff; margin: 0; font-size: 26px; font-weight: 700; }}
    .body {{ padding: 36px 32px; }}
    .message {{ color: #475569; font-size: 15px; line-height: 1.6; }}
    .footer {{ background: #f8fafc; padding: 20px 32px; text-align: center; color: #94a3b8; font-size: 12px; border-top: 1px solid #e2e8f0; }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <h1>Appointment Cancelled</h1>
    </div>
    <div class="body">
      <p class="message">Hi {booking.patient_name},</p>
      <p class="message">
        Your appointment for <strong>{booking.service.name}</strong> on <strong>{date_str}</strong>
        at <strong>{time_str}</strong> with <strong>{booking.dentist.full_name}</strong> has been cancelled.
      </p>
      <p class="message">
        We hope to see you again soon. You can book a new appointment at any time.
      </p>
    </div>
    <div class="footer">
      {settings.CLINIC_NAME} &bull; {settings.CLINIC_ADDRESS} &bull; {settings.CLINIC_PHONE}
    </div>
  </div>
</body>
</html>
"""


async def send_booking_confirmation(booking) -> None:
    confirm_url = f"{settings.BASE_URL}/book/confirm/{booking.token}"
    cancel_url = f"{settings.BASE_URL}/book/cancel/{booking.token}"
    html = _booking_email_html(booking, confirm_url, cancel_url)
    await send_email(
        to=booking.patient_email,
        subject=f"Confirm your appointment at {settings.CLINIC_NAME}",
        html_body=html,
    )


async def send_cancellation_notice(booking) -> None:
    html = _cancellation_email_html(booking)
    await send_email(
        to=booking.patient_email,
        subject=f"Your appointment has been cancelled — {settings.CLINIC_NAME}",
        html_body=html,
    )
