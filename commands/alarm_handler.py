"""
Alarm ve zamanlayıcı handler'ı.
"""

import threading
import datetime
import time
from commands.handlers import BaseHandler


class AlarmHandler(BaseHandler):
    TRIGGERS = ["alarm", "zamanlayıcı", "hatırlat", "dakika sonra", "saniye sonra", "timer"]

    def __init__(self):
        self.speak_func = None  # assistant tarafından set edilecek

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        # Zamanlayıcı: "5 dakika sonra hatırlat"
        words = command.split()
        for i, word in enumerate(words):
            if word.isdigit():
                sayi = int(word)
                if i + 1 < len(words):
                    birim = words[i + 1]
                    if "dakika" in birim:
                        saniye = sayi * 60
                        self._set_timer(saniye, f"{sayi} dakika doldu!")
                        return f"{sayi} dakika sonra hatırlatacağım."
                    elif "saniye" in birim:
                        self._set_timer(sayi, f"{sayi} saniye doldu!")
                        return f"{sayi} saniye sonra hatırlatacağım."
                    elif "saat" in birim:
                        saniye = sayi * 3600
                        self._set_timer(saniye, f"{sayi} saat doldu!")
                        return f"{sayi} saat sonra hatırlatacağım."

        return "Kaç dakika veya saniye sonra hatırlatmamı istiyorsunuz?"

    def _set_timer(self, saniye: int, mesaj: str):
        def timer():
            time.sleep(saniye)
            print(f"\n⏰ {mesaj}")
            if self.speak_func:
                self.speak_func(mesaj)

        t = threading.Thread(target=timer, daemon=True)
        t.start()
