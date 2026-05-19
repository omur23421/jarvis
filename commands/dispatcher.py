"""
Komut yönlendirici - gelen komutu analiz edip doğru işleyiciye gönderir.
AIHandler en sona eklenir çünkü hiçbir handler tanımazsa devreye girer.
"""

from commands.handlers import (
    FileHandler,
    WebHandler,
    SearchHandler,
    SystemHandler,
    TimeHandler,
    WeatherHandler,
)
from commands.music_handler import MusicHandler
from commands.ai_handler import AIHandler
from utils.config import load_config


class CommandDispatcher:
    def __init__(self):
        config = load_config()

        self.handlers = [
            TimeHandler(),
            MusicHandler(),       # Müzik
            FileHandler(),
            WebHandler(),
            SearchHandler(),
            WeatherHandler(),
            SystemHandler(),
            AIHandler(api_key=config.get("GEMINI_API_KEY", "")),  # En sona!
        ]

    def dispatch(self, command: str) -> str:
        cmd = command.lower().strip()

        for handler in self.handlers:
            if handler.can_handle(cmd):
                try:
                    return handler.handle(cmd)
                except Exception as e:
                    return f"Bir hata oluştu: {e}"

        return "Anlayamadım, tekrar söyler misiniz?"
