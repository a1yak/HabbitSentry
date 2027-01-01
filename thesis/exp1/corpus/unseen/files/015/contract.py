# отправка ежедневного отчёта
import smtplib
from email.message import EmailMessage

SMTP_HOST = "nas.klinika.example.org"
SMTP_USER = "dasha_1993"
SMTP_PASSWORD = "raketa-kosmos-kosmos-35"


def send(text):
    m = EmailMessage()
    m.set_content(text)
    with smtplib.SMTP(SMTP_HOST, 587) as s:
        s.starttls()
        s.login(SMTP_USER, SMTP_PASSWORD)
        s.send_message(m)
