"""
Haber ve hava durumu handler'ı.
"""

import urllib.request
import urllib.parse
import json
import webbrowser
from commands.handlers import BaseHandler
from utils.config import load_config


class NewsHandler(BaseHandler):
    TRIGGERS = ["haber", "haberler", "son dakika", "gündem", "ne oldu"]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        config = load_config()
        api_key = config.get("NEWS_API_KEY", "")

        if not api_key:
            # API key yoksa Google News aç
            webbrowser.open("https://news.google.com/rss?hl=tr&gl=TR&ceid=TR:tr")
            return "Google Haberler açıldı."

        try:
            url = f"https://newsapi.org/v2/top-headlines?country=tr&pageSize=5&apiKey={api_key}"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode())

            articles = data.get("articles", [])
            if not articles:
                return "Şu an haber bulunamadı."

            headlines = [a["title"] for a in articles[:3]]
            return "Son haberler: " + " | ".join(headlines)
        except Exception as e:
            webbrowser.open("https://www.hurriyet.com.tr")
            return "Haberler açıldı."


class WeatherAutoHandler(BaseHandler):
    TRIGGERS = ["bugün hava nasıl", "dışarısı nasıl", "hava kaç derece", "yağmur yağacak mı"]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        config = load_config()
        api_key = config.get("WEATHER_API_KEY", "")
        city = "Ankara"

        # Şehir çıkar
        for word in command.split():
            if len(word) > 3 and word not in ["hava", "nasıl", "bugün", "dışarısı", "derece", "yağmur", "yağacak"]:
                city = word
                break

        if not api_key:
            url = f"https://wttr.in/{urllib.parse.quote(city)}?lang=tr"
            webbrowser.open(url)
            return f"{city} hava durumu açıldı."

        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=tr"
            with urllib.request.urlopen(url, timeout=10) as resp:
                data = json.loads(resp.read().decode())

            temp = round(data["main"]["temp"])
            feels = round(data["main"]["feels_like"])
            desc = data["weather"][0]["description"]
            humidity = data["main"]["humidity"]

            return (f"{city}'de hava {temp} derece, hissedilen {feels} derece. "
                    f"{desc.capitalize()}. Nem oranı yüzde {humidity}.")
        except Exception:
            webbrowser.open(f"https://wttr.in/{urllib.parse.quote(city)}?lang=tr")
            return f"{city} hava durumu açıldı."
