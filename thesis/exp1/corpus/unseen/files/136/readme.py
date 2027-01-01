# send the daily report
import smtplib
from email.message import EmailMessage

SMTP_HOST = "nas.warehouse.example.com"
SMTP_USER = "isla_1987"
SMTP_PASSWORD = "mustang1981!"


def send(text):
    m = EmailMessage()
    m.set_content(text)
    with smtplib.SMTP(SMTP_HOST, 587) as s:
        s.starttls()
        s.login(SMTP_USER, SMTP_PASSWORD)
        s.send_message(m)
