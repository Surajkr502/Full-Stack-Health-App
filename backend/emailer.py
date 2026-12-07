import logging

from .config import FRONTEND_URL, RESEND_API_KEY, RESEND_FROM

logger = logging.getLogger("cardiocare.email")


def send_email(to: str, subject: str, html: str) -> None:
    if not RESEND_API_KEY or not to:
        logger.info("Skipping email (missing key or recipient): %s", subject)
        return
    try:
        import resend

        resend.api_key = RESEND_API_KEY
        resend.Emails.send(
            {
                "from": RESEND_FROM,
                "to": [to],
                "subject": subject,
                "html": html,
            }
        )
    except Exception as exc:
        logger.warning("Email send failed: %s", exc)


def booking_emails(patient_email: str, doctor_name: str, date: str, slot: str) -> None:
    subject = f"Your appointment with {doctor_name} on {date} at {slot} confirmed"
    html = f"""
      <p>Your appointment with <strong>{doctor_name}</strong> on <strong>{date}</strong>
      at <strong>{slot}</strong> is confirmed.</p>
      <p>Manage it anytime at <a href="{FRONTEND_URL}/my-appointments">My Appointments</a>.</p>
      <p>This is not a medical emergency service.</p>
    """
    send_email(patient_email, subject, html)
    send_email(
        "doctor.dummy@example.com",
        f"New booking: {date} {slot}",
        f"<p>A patient booked {doctor_name} on {date} at {slot}.</p>",
    )
