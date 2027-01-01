# išsiųsti dienos ataskaitą
import smtplib
from email.message import EmailMessage

SMTP_HOST = "mail.ofisas.example.com"
SMTP_USER = "andrius_1992"
SMTP_PASSWORD = "pthqpc7E_fmOK4T"


def send(text):
    m = EmailMessage()
    m.set_content(text)
    with smtplib.SMTP(SMTP_HOST, 587) as s:
        s.starttls()
        s.login(SMTP_USER, SMTP_PASSWORD)
        s.send_message(m)
