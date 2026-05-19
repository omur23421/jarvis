"""
Google Gemini API ile akıllı sohbet handler'ı.
"""

import os
import urllib.request
import json
import time
from commands.handlers import BaseHandler


class AIHandler(BaseHandler):

    SYSTEM_PROMPT = (
        "Sen Jarvis adında Türkçe konuşan kişisel bir masaüstü asistanısın. "
        "Kullanıcının sorularını kısa, net ve samimi bir şekilde yanıtla. "
        "Cevapların sesli okunacağı için emoji veya özel karakter kullanma. "
        "Mümkün olduğunca 2-3 cümleyle cevap ver."
    )

    # flash-lite daha yüksek rate limit'e sahip ve ücretsiz
    API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-lite:generateContent"

    def __init__(self, api_key: str = ""):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        self.conversation_history = []
        self._last_call = 0

    def can_handle(self, command: str) -> bool:
        return True  # fallback

    def handle(self, command: str) -> str:
        if not self.api_key:
            return "API anahtarı bulunamadı. .env dosyasına GEMINI_API_KEY ekle."

        # Rate limit koruması: ardarda çok hızlı istek atmayı önle
        elapsed = time.time() - self._last_call
        if elapsed < 2:
            time.sleep(2 - elapsed)

        self.conversation_history.append({
            "role": "user",
            "parts": [{"text": command}]
        })

        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]

        try:
            self._last_call = time.time()
            response_text = self._call_api()
            self.conversation_history.append({
                "role": "model",
                "parts": [{"text": response_text}]
            })
            return response_text
        except urllib.error.HTTPError as e:
            if e.code == 429:
                return "Çok fazla istek gönderildi, birkaç saniye bekleyip tekrar dene."
            return f"API hatası: {e.code}"
        except Exception as e:
            return f"Yapay zeka yanıt veremedi: {e}"

    def _call_api(self) -> str:
        payload = json.dumps({
            "system_instruction": {
                "parts": [{"text": self.SYSTEM_PROMPT}]
            },
            "contents": self.conversation_history,
            "generationConfig": {
                "maxOutputTokens": 300,
                "temperature": 0.7,
            }
        }).encode("utf-8")

        url = f"{self.API_URL}?key={self.api_key}"
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
