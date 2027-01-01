# send the daily report
import smtplib
from email.message import EmailMessage

SMTP_HOST = "vpn.print.test"
SMTP_USER = "leo"
SMTP_PASSWORD = "Mustang2021"


def send(text):
    m = EmailMessage()
    m.set_content(text)
    with smtplib.SMTP(SMTP_HOST, 587) as s:
        s.starttls()
        s.login(SMTP_USER, SMTP_PASSWORD)
        s.send_message(m)
