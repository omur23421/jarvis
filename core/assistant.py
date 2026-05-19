"""
Asistan çekirdeği - dinleme, konuşma ve komut işleme.
"""

import datetime
import speech_recognition as sr
import pyttsx3
from commands.dispatcher import CommandDispatcher


class Assistant:
    def __init__(self):
        # Metin-Ses motoru
        self.engine = pyttsx3.init()
        self._configure_voice()

        # Ses tanıma
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        # Komut yönlendirici
        self.dispatcher = CommandDispatcher()

        # Mod: "voice" veya "text"
        self.mode = self._detect_mode()

    def _configure_voice(self):
        """Türkçe ses ayarları."""
        voices = self.engine.getProperty("voices")
        # Türkçe ses varsa seç, yoksa ilk sesi kullan
        for voice in voices:
            if "turkish" in voice.name.lower() or "tr" in voice.id.lower():
                self.engine.setProperty("voice", voice.id)
                break
        self.engine.setProperty("rate", 165)   # konuşma hızı
        self.engine.setProperty("volume", 0.9)

    def _detect_mode(self) -> str:
        """Mikrofon var mı kontrol et."""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.2)
            return "voice"
        except Exception:
            print("⚠️  Mikrofon bulunamadı, metin moduna geçildi.\n")
            return "text"

    # ------------------------------------------------------------------ #
    #  Konuşma
    # ------------------------------------------------------------------ #

    def speak(self, text: str):
        """Metni sesli oku ve terminale yaz."""
        print(f"🤖 Jarvis: {text}")
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception:
            pass  # ses çıkışı yoksa sessizce devam et

    def greet(self):
        hour = datetime.datetime.now().hour
        if 6 <= hour < 12:
            greeting = "Günaydın! Ben Jarvis, nasıl yardımcı olabilirim?"
        elif 12 <= hour < 18:
            greeting = "İyi günler! Ben Jarvis, emrinizdeyim."
        else:
            greeting = "İyi akşamlar! Ben Jarvis, nasıl yardımcı olabilirim?"
        self.speak(greeting)

    # ------------------------------------------------------------------ #
    #  Dinleme
    # ------------------------------------------------------------------ #

    def listen(self) -> str:
        """Ses veya metin girişi al."""
        if self.mode == "voice":
            return self._listen_voice()
        return self._listen_text()

    def _listen_voice(self) -> str:
        print("🎤 Dinliyorum...", end=" ", flush=True)
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = self.recognizer.listen(source, timeout=6, phrase_time_limit=10)
            text = self.recognizer.recognize_google(audio, language="tr-TR")
            print(f"('{text}')")
            return text
        except sr.WaitTimeoutError:
            print("(zaman aşımı)")
            return ""
        except sr.UnknownValueError:
            print("(anlaşılamadı)")
            self.speak("Anlayamadım, tekrar söyler misiniz?")
            return ""
        except sr.RequestError as e:
            print(f"(API hatası: {e})")
            self.speak("İnternet bağlantısı sorunu var.")
            return ""

    def _listen_text(self) -> str:
        try:
            text = input("💬 Siz: ").strip()
            return text
        except EOFError:
            return "exit"

    # ------------------------------------------------------------------ #
    #  İşleme
    # ------------------------------------------------------------------ #

    def process(self, command: str):
        """Komutu yönlendir ve yanıt ver."""
        response = self.dispatcher.dispatch(command)
        if response:
            self.speak(response)
