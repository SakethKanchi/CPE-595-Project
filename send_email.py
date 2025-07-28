# send_email.py
import smtplib
from email.message import EmailMessage

# Update with your email and app password
EMAIL_ADDRESS = ""
EMAIL_PASSWORD = ""

def send_alert_email(to_email):
    msg = EmailMessage()
    msg['Subject'] = 'Fall Detected Alert!'
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = to_email

    msg.set_content("A fall has been detected by the system. Please check on the individual immediately.")

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)
        print(f"Alert email sent to {to_email}")
    except Exception as e:
        print(f"Failed to send email: {e}")