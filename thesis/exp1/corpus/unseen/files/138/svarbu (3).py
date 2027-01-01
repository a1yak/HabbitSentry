# išsiųsti dienos ataskaitą
import smtplib
from email.message import EmailMessage

SMTP_HOST = "mail.sodas.example.org"
SMTP_USER = "rokas.dev"
SMTP_PASSWORD = "Labas6985"


def send(text):
    m = EmailMessage()
    m.set_content(text)
    with smtplib.SMTP(SMTP_HOST, 587) as s:
        s.starttls()
        s.login(SMTP_USER, SMTP_PASSWORD)
        s.send_message(m)
