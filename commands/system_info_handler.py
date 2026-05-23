"""
Bilgisayar bilgileri ve hava durumu handler'ı.
"""

import platform
import datetime
import webbrowser
import urllib.parse
from commands.handlers import BaseHandler

try:
    import psutil
    PSUTIL = True
except ImportError:
    PSUTIL = False


class SystemInfoHandler(BaseHandler):
    TRIGGERS = [
        "bilgisayar bilgisi", "sistem bilgisi", "ram", "işlemci", "cpu",
        "disk", "batarya", "pil", "bellek"
    ]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        if not PSUTIL:
            return ("Sistem bilgisi için 'pip install psutil' komutunu çalıştırın.")

        bilgi = []

        if any(t in command for t in ["ram", "bellek"]):
            ram = psutil.virtual_memory()
            bilgi.append(f"RAM: {ram.percent}% kullanımda, {round(ram.available/1024**3, 1)} GB boş")

        elif any(t in command for t in ["işlemci", "cpu"]):
            cpu = psutil.cpu_percent(interval=1)
            bilgi.append(f"İşlemci kullanımı: {cpu}%")

        elif any(t in command for t in ["disk"]):
            disk = psutil.disk_usage("/")
            bilgi.append(f"Disk: {disk.percent}% dolu, {round(disk.free/1024**3, 1)} GB boş")

        elif any(t in command for t in ["batarya", "pil"]):
            try:
                batarya = psutil.sensors_battery()
                if batarya:
                    durum = "şarjda" if batarya.power_plugged else "pilde"
                    bilgi.append(f"Batarya: {round(batarya.percent)}% - {durum}")
                else:
                    bilgi.append("Batarya bilgisi alınamadı.")
            except Exception:
                bilgi.append("Batarya bilgisi alınamadı.")

        else:
            # Genel bilgi
            if PSUTIL:
                ram = psutil.virtual_memory()
                cpu = psutil.cpu_percent(interval=0.5)
                bilgi.append(f"İşlemci {cpu}% kullanımda")
                bilgi.append(f"RAM {ram.percent}% dolu")

            bilgi.append(f"Sistem: {platform.system()} {platform.release()}")

        return ". ".join(bilgi) if bilgi else "Bilgi alınamadı."


class WeatherDetailHandler(BaseHandler):
    TRIGGERS = ["hava", "hava durumu", "sıcaklık", "yağmur", "dışarısı"]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        city = "Istanbul"
        words = command.split()
        for i, word in enumerate(words):
            if word in ["hava", "durumu"] and i + 1 < len(words):
                city = words[i + 1]
                break

        url = f"https://wttr.in/{urllib.parse.quote(city)}?lang=tr"
        webbrowser.open(url)
        return f"{city} için hava durumu açılıyor."
