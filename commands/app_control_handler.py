"""
Uygulama kontrolü - sesle uygulama aç/kapat.
"""

import subprocess
import platform
import psutil
from commands.handlers import BaseHandler


class AppControlHandler(BaseHandler):

    APPS = {
        # Tarayıcılar
        "chrome": {"win": "chrome", "mac": "Google Chrome", "linux": "google-chrome"},
        "firefox": {"win": "firefox", "mac": "Firefox", "linux": "firefox"},
        "edge": {"win": "msedge", "mac": "Microsoft Edge", "linux": "msedge"},

        # Ofis
        "word": {"win": "winword", "mac": "Microsoft Word", "linux": "libreoffice"},
        "excel": {"win": "excel", "mac": "Microsoft Excel", "linux": "libreoffice --calc"},
        "powerpoint": {"win": "powerpnt", "mac": "Microsoft PowerPoint", "linux": "libreoffice --impress"},
        "not defteri": {"win": "notepad", "mac": "TextEdit", "linux": "gedit"},

        # Geliştirici
        "vs code": {"win": "code", "mac": "Visual Studio Code", "linux": "code"},
        "terminal": {"win": "cmd", "mac": "Terminal", "linux": "gnome-terminal"},

        # Medya
        "spotify": {"win": "spotify", "mac": "Spotify", "linux": "spotify"},
        "vlc": {"win": "vlc", "mac": "VLC", "linux": "vlc"},

        # Sistem
        "görev yöneticisi": {"win": "taskmgr", "mac": "Activity Monitor", "linux": "gnome-system-monitor"},
        "dosya gezgini": {"win": "explorer", "mac": "Finder", "linux": "nautilus"},
    }

    CLOSE_TRIGGERS = ["kapat", "kapat ", "kapat:"]
    OPEN_TRIGGERS = ["aç ", "başlat ", "çalıştır "]

    def can_handle(self, command: str) -> bool:
        has_trigger = any(t in command for t in self.OPEN_TRIGGERS + self.CLOSE_TRIGGERS)
        has_app = any(app in command for app in self.APPS)
        return has_trigger and has_app

    def handle(self, command: str) -> str:
        system = platform.system().lower()
        sys_key = "win" if system == "windows" else ("mac" if system == "darwin" else "linux")

        # Kapatma
        if any(t in command for t in self.CLOSE_TRIGGERS):
            for app_name in self.APPS:
                if app_name in command:
                    return self._close_app(app_name)

        # Açma
        for app_name, paths in self.APPS.items():
            if app_name in command:
                app_cmd = paths.get(sys_key, "")
                if not app_cmd:
                    return f"{app_name} bu sistemde desteklenmiyor."
                try:
                    if system == "windows":
                        subprocess.Popen(app_cmd, shell=True)
                    elif system == "darwin":
                        subprocess.Popen(["open", "-a", app_cmd])
                    else:
                        subprocess.Popen(app_cmd.split())
                    return f"{app_name.capitalize()} açılıyor."
                except Exception as e:
                    return f"{app_name} açılamadı: {e}"

        return "Hangi uygulamayı açmamı istiyorsunuz?"

    def _close_app(self, app_name: str) -> str:
        killed = []
        for proc in psutil.process_iter(["name"]):
            try:
                if app_name.lower() in proc.info["name"].lower():
                    proc.kill()
                    killed.append(proc.info["name"])
            except Exception:
                pass
        if killed:
            return f"{app_name.capitalize()} kapatıldı."
        return f"{app_name} çalışmıyor."
