import os
import smtplib
from email.message import EmailMessage


def send_alert_email(to_email):
    email_address = os.getenv("EMAIL_ADDRESS")
    email_password = os.getenv("EMAIL_PASSWORD")
    if not email_address or not email_password:
        return "Email alert not sent. Set EMAIL_ADDRESS and EMAIL_PASSWORD."

    msg = EmailMessage()
    msg['Subject'] = 'Fall Detected Alert!'
    msg['From'] = email_address
    msg['To'] = to_email
    msg.set_content("A fall has been detected by the system. Please check on the individual immediately.")

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(email_address, email_password)
            smtp.send_message(msg)
    except (OSError, ValueError):
        return "Email alert not sent. Check the SMTP connection and credentials."
    return None
