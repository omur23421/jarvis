# 🤖 JARVIS — Kişisel Python AI Asistanı

Sesli ve yazılı komutlarla çalışan, Türkçe destekli kişisel masaüstü asistanı.

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey?style=flat-square)
![License](https://img.shields.io/badge/Lisans-MIT-green?style=flat-square)

---

## ✨ Özellikler

| Komut | Örnek |
|---|---|
| 🕐 Saat / Tarih | *"Saat kaç?"*, *"Bugün ne günü?"* |
| 📁 Dosya / Klasör Aç | *"Belgeler klasörünü aç"*, *"resimler.png aç"* |
| 🌐 Web Sitesi Aç | *"YouTube aç"*, *"GitHub aç"* |
| 🔍 Google'da Ara | *"Python öğren arat"*, *"hava durumu ara"* |
| 🌤 Hava Durumu | *"İstanbul hava durumu"* |
| 🖥 Sistem | *"Hesap makinesi aç"*, *"Not defteri aç"* |
| ❓ Yardım | *"Yardım"* |

---

## 🚀 Kurulum

### 1. Depoyu klonla

```bash
git clone https://github.com/KULLANICI_ADIN/jarvis.git
cd jarvis
```

### 2. Sanal ortam oluştur (önerilir)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Bağımlılıkları yükle

```bash
pip install -r requirements.txt
```

> **Linux kullanıcıları** için ek paket:
> ```bash
> sudo apt-get install python3-pyaudio portaudio19-dev espeak
> ```

> **macOS kullanıcıları** için:
> ```bash
> brew install portaudio
> ```

---

## ▶️ Çalıştırma

```bash
python main.py
```

Mikrofon bulunamazsa otomatik olarak **metin moduna** geçer.

---

## 📁 Proje Yapısı

```
jarvis/
├── main.py                  # Giriş noktası
├── requirements.txt
├── README.md
├── core/
│   ├── __init__.py
│   └── assistant.py         # Dinleme, konuşma, işleme
└── commands/
    ├── __init__.py
    ├── dispatcher.py         # Komut yönlendirici
    └── handlers.py           # Tüm komut işleyicileri
```

---

## 🔧 Yeni Komut Eklemek

`commands/handlers.py` dosyasına yeni bir sınıf ekle:

```python
class MuzikHandler(BaseHandler):
    TRIGGERS = ["müzik çal", "şarkı aç", "spotify aç"]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        webbrowser.open("https://open.spotify.com")
        return "Spotify açıldı."
```

Sonra `dispatcher.py` içindeki `self.handlers` listesine ekle:

```python
from commands.handlers import MuzikHandler

self.handlers = [
    ...
    MuzikHandler(),
]
```

---

## 📦 Bağımlılıklar

| Paket | Açıklama |
|---|---|
| `SpeechRecognition` | Google Speech API ile ses tanıma |
| `pyttsx3` | Çevrimdışı metin-ses dönüşümü |
| `pyaudio` | Mikrofon erişimi |
| `requests` | HTTP istekleri |

---

## 📄 Lisans

MIT © 2024
