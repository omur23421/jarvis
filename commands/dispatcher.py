"""
Komut yönlendirici — tüm handler'ları yönetir.
"""

from commands.handlers import FileHandler, WebHandler, SearchHandler, SystemHandler, TimeHandler
from commands.music_handler import MusicHandler
from commands.notes_handler import NotesHandler
from commands.alarm_handler import AlarmHandler
from commands.mail_handler import MailHandler
from commands.system_info_handler import SystemInfoHandler
from commands.app_control_handler import AppControlHandler
from commands.news_handler import NewsHandler, WeatherAutoHandler
from commands.face_handler import FaceHandler
from commands.ai_handler import AIHandler
from utils.config import load_config


class CommandDispatcher:
    def __init__(self, speak_func=None):
        config = load_config()

        alarm = AlarmHandler()
        alarm.speak_func = speak_func

        self.handlers = [
            TimeHandler(),
            NotesHandler(),
            alarm,
            MailHandler(),
            SystemInfoHandler(),
            AppControlHandler(),       # Uygulama aç/kapat
            NewsHandler(),             # Haberler
            WeatherAutoHandler(),      # Hava durumu
            FaceHandler(),             # Yüz tanıma
            MusicHandler(),
            FileHandler(),
            WebHandler(),
            SearchHandler(),
            AIHandler(api_key=config.get("GEMINI_API_KEY", "")),  # En sona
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
