"""
Not alma ve hatırlatma handler'ı.
Notları notes.txt dosyasına kaydeder.
"""

import os
import datetime
from commands.handlers import BaseHandler

NOTES_FILE = os.path.join(os.path.expanduser("~"), "jarvis_notlar.txt")


class NotesHandler(BaseHandler):
    TRIGGERS = ["not al", "not ekle", "yaz", "kaydet", "notlarım", "notları göster", "notları oku"]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        if any(t in command for t in ["notlarım", "notları göster", "notları oku"]):
            return self._read_notes()
        return self._save_note(command)

    def _save_note(self, command: str) -> str:
        note = command
        for trigger in ["not al", "not ekle", "yaz", "kaydet"]:
            note = note.replace(trigger, "").strip()

        if not note:
            return "Ne kaydetmemi istiyorsunuz?"

        now = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
        with open(NOTES_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{now}] {note}\n")

        return f"Not kaydedildi: {note}"

    def _read_notes(self) -> str:
        if not os.path.exists(NOTES_FILE):
            return "Henüz hiç not yok."

        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()

        if not lines:
            return "Henüz hiç not yok."

        son_5 = lines[-5:]
        return f"Son {len(son_5)} notunuz: " + " | ".join([l.strip() for l in son_5])
