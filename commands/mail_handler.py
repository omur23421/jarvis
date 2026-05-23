"""
Mail gönderme handler'ı.
Gmail SMTP kullanır.
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from commands.handlers import BaseHandler
from utils.config import load_config


class MailHandler(BaseHandler):
    TRIGGERS = ["mail gönder", "email gönder", "mail at", "email at", "mesaj gönder"]

    def __init__(self):
        config = load_config()
        self.email = config.get("GMAIL_ADDRESS", "")
        self.password = config.get("GMAIL_APP_PASSWORD", "")

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        if not self.email or not self.password:
            return ("Mail göndermek için .env dosyasına GMAIL_ADDRESS ve "
                    "GMAIL_APP_PASSWORD eklemeniz gerekiyor.")

        # Basit format: "mail gönder ali@gmail.com konu mesaj"
        parts = command
        for t in self.TRIGGERS:
            parts = parts.replace(t, "").strip()

        words = parts.split()
        if len(words) < 2:
            return "Kullanım: 'mail gönder alici@gmail.com Konu Mesaj içeriği'"

        alici = words[0]
        konu = words[1] if len(words) > 1 else "Jarvis'ten mesaj"
        icerik = " ".join(words[2:]) if len(words) > 2 else "Jarvis tarafından gönderildi."

        try:
            msg = MIMEMultipart()
            msg["From"] = self.email
            msg["To"] = alici
            msg["Subject"] = konu
            msg.attach(MIMEText(icerik, "plain", "utf-8"))

            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(self.email, self.password)
                server.send_message(msg)

            return f"{alici} adresine mail gönderildi."
        except Exception as e:
            return f"Mail gönderilemedi: {e}"
