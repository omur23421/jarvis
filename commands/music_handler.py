"""
Müzik handler'ı - YouTube ve Spotify desteği.
"""

import webbrowser
import urllib.parse
from commands.handlers import BaseHandler


class MusicHandler(BaseHandler):

    MUSIC_KEYWORDS = [
        "müzik", "şarkı", "çal", "dinle", "spotify", "youtube",
        "eminem", "tarkan", "sezen", "aksu", "rap", "pop", "rock",
        "parça", "albüm", "sanatçı", "beat", "remix", "şarkıcı"
    ]

    def can_handle(self, command: str) -> bool:
        direct = ["müzik", "şarkı", "çal", "spotify", "youtube müzik"]
        if any(t in command for t in direct):
            return True
        if ("aç" in command or "dinle" in command):
            if any(k in command for k in self.MUSIC_KEYWORDS):
                return True
        return False

    def handle(self, command: str) -> str:
        if "spotify" in command:
            webbrowser.open("https://open.spotify.com")
            return "Spotify açıldı."

        query = command
        for word in ["bana", "müzik çal", "şarkı çal", "çal", "dinle",
                     "müzik aç", "şarkı aç", "youtube müzik", "müzik", "aç"]:
            query = query.replace(word, "").strip()

        if not query:
            webbrowser.open("https://music.youtube.com")
            return "YouTube Müzik açıldı."

        url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
        webbrowser.open(url)
        return f"'{query}' YouTube'da açılıyor."
