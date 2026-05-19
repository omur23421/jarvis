"""
Komut işleyicileri - her handler belirli komut tipini yönetir.
"""

import os
import subprocess
import webbrowser
import datetime
import platform
import urllib.parse
from abc import ABC, abstractmethod


# ======================================================================
# Temel sınıf
# ======================================================================

class BaseHandler(ABC):
    @abstractmethod
    def can_handle(self, command: str) -> bool:
        pass

    @abstractmethod
    def handle(self, command: str) -> str:
        pass


# ======================================================================
# Saat / Tarih
# ======================================================================

class TimeHandler(BaseHandler):
    TRIGGERS = ["saat", "tarih", "gün", "bugün ne", "kaçta", "zaman"]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        now = datetime.datetime.now()
        if any(t in command for t in ["tarih", "bugün", "gün"]):
            days = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
            months = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
                      "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
            return (f"Bugün {days[now.weekday()]}, "
                    f"{now.day} {months[now.month - 1]} {now.year}.")
        return f"Şu an saat {now.strftime('%H:%M')}."


# ======================================================================
# Dosya İşlemleri
# ======================================================================

class FileHandler(BaseHandler):
    OPEN_TRIGGERS = ["dosya aç", "aç ", "dosyayı aç", "klasör aç", "belge aç"]
    LIST_TRIGGERS = ["dosyaları listele", "klasör içeriği", "ne var burada", "listele"]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.OPEN_TRIGGERS + self.LIST_TRIGGERS)

    def handle(self, command: str) -> str:
        # Listeleme
        if any(t in command for t in self.LIST_TRIGGERS):
            return self._list_directory(command)

        # Dosya / klasör açma
        return self._open_file(command)

    def _open_file(self, command: str) -> str:
        # Komuttan yolu çıkar
        for trigger in self.OPEN_TRIGGERS:
            command = command.replace(trigger, "").strip()

        path = command.strip("\"'").strip()

        # Kısa yol genişlet
        path = os.path.expanduser(path) if path.startswith("~") else path

        if not path:
            # Masaüstünü aç
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            path = desktop if os.path.exists(desktop) else os.path.expanduser("~")

        if not os.path.exists(path):
            # Ev dizininde ara
            home_path = os.path.join(os.path.expanduser("~"), path)
            if os.path.exists(home_path):
                path = home_path
            else:
                return f"'{path}' bulunamadı."

        try:
            system = platform.system()
            if system == "Windows":
                os.startfile(path)
            elif system == "Darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
            return f"'{os.path.basename(path)}' açıldı."
        except Exception as e:
            return f"Açılamadı: {e}"

    def _list_directory(self, command: str) -> str:
        path = os.path.expanduser("~")
        try:
            items = os.listdir(path)
            folders = [i for i in items if os.path.isdir(os.path.join(path, i))]
            files = [i for i in items if os.path.isfile(os.path.join(path, i))]
            result = f"Ev dizininde {len(folders)} klasör, {len(files)} dosya var."
            if folders:
                result += f" Klasörler: {', '.join(folders[:5])}"
                if len(folders) > 5:
                    result += f" ve {len(folders)-5} tane daha."
            return result
        except Exception as e:
            return f"Listelenemedi: {e}"


# ======================================================================
# Web Tarayıcı
# ======================================================================

class WebHandler(BaseHandler):
    SITES = {
        "google": "https://google.com",
        "youtube": "https://youtube.com",
        "github": "https://github.com",
        "twitter": "https://twitter.com",
        "instagram": "https://instagram.com",
        "facebook": "https://facebook.com",
        "wikipedia": "https://wikipedia.org",
        "reddit": "https://reddit.com",
        "netflix": "https://netflix.com",
        "gmail": "https://mail.google.com",
    }
    OPEN_TRIGGERS = ["aç ", "git ", "gir "]

    def can_handle(self, command: str) -> bool:
        has_trigger = any(t in command for t in self.OPEN_TRIGGERS)
        has_site = any(s in command for s in self.SITES)
        has_url = "http" in command or "www." in command
        return has_trigger or has_site or has_url

    def handle(self, command: str) -> str:
        # Direkt URL
        if "http" in command or "www." in command:
            url = [w for w in command.split() if "http" in w or "www." in w]
            if url:
                u = url[0] if url[0].startswith("http") else "https://" + url[0]
                webbrowser.open(u)
                return f"Sayfa açılıyor: {u}"

        # Bilinen site
        for site, url in self.SITES.items():
            if site in command:
                webbrowser.open(url)
                return f"{site.capitalize()} açıldı."

        # Tetikleyiciden sonra gelen kelime
        for trigger in self.OPEN_TRIGGERS:
            if trigger in command:
                target = command.split(trigger, 1)[-1].strip()
                if target:
                    url = f"https://{target}" if "." in target else f"https://www.google.com/search?q={urllib.parse.quote(target)}"
                    webbrowser.open(url)
                    return f"'{target}' açılıyor."

        return "Hangi siteyi açmamı istiyorsunuz?"


# ======================================================================
# Arama
# ======================================================================

class SearchHandler(BaseHandler):
    TRIGGERS = ["ara ", "arat ", "arama yap", "google'da ara", "search"]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        query = command
        for trigger in self.TRIGGERS:
            query = query.replace(trigger, "").strip()

        if not query:
            return "Ne aramamı istiyorsunuz?"

        url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
        webbrowser.open(url)
        return f"'{query}' için Google'da arama yapılıyor."


# ======================================================================
# Sistem Komutları
# ======================================================================

class SystemHandler(BaseHandler):
    TRIGGERS = {
        "yardım": "_help",
        "bilgisayarı kapat": "_shutdown",
        "ekran görüntüsü": "_screenshot",
        "hesap makinesi": "_calculator",
        "not defteri": "_notepad",
        "komut istemi": "_terminal",
    }

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        for trigger, method in self.TRIGGERS.items():
            if trigger in command:
                return getattr(self, method)()
        return "Sistem komutu anlaşılamadı."

    def _help(self) -> str:
        return ("Yapabileceklerim: saat ve tarih söyleme, dosya/klasör açma, "
                "Google'da arama, web sitesi açma, hava durumu ve sistem komutları. "
                "Örnek: 'YouTube aç', 'Python arat', 'saat kaç'.")

    def _shutdown(self) -> str:
        system = platform.system()
        if system == "Windows":
            subprocess.Popen(["shutdown", "/s", "/t", "60"])
        else:
            subprocess.Popen(["shutdown", "-h", "+1"])
        return "Bilgisayar 1 dakika içinde kapanacak. İptal için 'kapatmayı iptal et' deyin."

    def _screenshot(self) -> str:
        try:
            import pyautogui
            path = os.path.join(os.path.expanduser("~"), "Desktop",
                                f"ekran_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
            pyautogui.screenshot(path)
            return f"Ekran görüntüsü kaydedildi: {os.path.basename(path)}"
        except ImportError:
            return "Ekran görüntüsü için 'pip install pyautogui' gerekli."

    def _calculator(self) -> str:
        system = platform.system()
        if system == "Windows":
            subprocess.Popen("calc")
        elif system == "Darwin":
            subprocess.Popen(["open", "-a", "Calculator"])
        else:
            for app in ["gnome-calculator", "kcalc", "xcalc"]:
                try:
                    subprocess.Popen([app])
                    break
                except FileNotFoundError:
                    continue
        return "Hesap makinesi açıldı."

    def _notepad(self) -> str:
        system = platform.system()
        if system == "Windows":
            subprocess.Popen("notepad")
        elif system == "Darwin":
            subprocess.Popen(["open", "-a", "TextEdit"])
        else:
            for app in ["gedit", "mousepad", "nano"]:
                try:
                    subprocess.Popen([app])
                    break
                except FileNotFoundError:
                    continue
        return "Not defteri açıldı."

    def _terminal(self) -> str:
        system = platform.system()
        if system == "Windows":
            subprocess.Popen("cmd")
        elif system == "Darwin":
            subprocess.Popen(["open", "-a", "Terminal"])
        else:
            for app in ["gnome-terminal", "xterm", "konsole"]:
                try:
                    subprocess.Popen([app])
                    break
                except FileNotFoundError:
                    continue
        return "Terminal açıldı."


# ======================================================================
# Hava Durumu
# ======================================================================

class WeatherHandler(BaseHandler):
    TRIGGERS = ["hava", "hava durumu", "dışarısı", "yağmur", "sıcaklık"]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        # Şehir çıkar
        city = "Istanbul"
        words = command.split()
        for i, word in enumerate(words):
            if word in ["hava", "durumu"] and i + 1 < len(words):
                city = words[i + 1]
                break

        url = f"https://wttr.in/{urllib.parse.quote(city)}?lang=tr"
        webbrowser.open(url)
        return f"{city} için hava durumu sayfası açılıyor."
