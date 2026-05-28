"""
Asistan çekirdeği — dinleme, konuşma, işleme.
"""

import datetime
import pyttsx3
from commands.dispatcher import CommandDispatcher

try:
    import speech_recognition as sr
    SR = True
except ImportError:
    SR = False


class Assistant:
    def __init__(self, gui_mode=False):
        self.gui_mode = gui_mode

        # Ses motoru
        self.engine = pyttsx3.init()
        self._configure_voice()

        # Dispatcher
        self.dispatcher = CommandDispatcher(speak_func=self.speak)

        # Ses tanıma
        if SR:
            self.recognizer = sr.Recognizer()
            try:
                self.microphone = sr.Microphone()
                self.mode = "voice"
            except Exception:
                self.mode = "text"
        else:
            self.mode = "text"

    def _configure_voice(self):
        voices = self.engine.getProperty("voices")
        for voice in voices:
            if "turkish" in voice.name.lower() or "tr" in voice.id.lower():
                self.engine.setProperty("voice", voice.id)
                break
        self.engine.setProperty("rate", 165)
        self.engine.setProperty("volume", 0.9)

    def speak(self, text: str):
        if not self.gui_mode:
            print(f"🤖 Jarvis: {text}")
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception:
            pass

    def greet(self):
        hour = datetime.datetime.now().hour
        if 6 <= hour < 12:
            greeting = "Günaydın! Ben Jarvis, nasıl yardımcı olabilirim?"
        elif 12 <= hour < 18:
            greeting = "İyi günler! Ben Jarvis, emrinizdeyim."
        else:
            greeting = "İyi akşamlar! Ben Jarvis, nasıl yardımcı olabilirim?"
        self.speak(greeting)

    def listen(self) -> str:
        if self.mode == "voice":
            return self._listen_voice()
        return self._listen_text()

    def _listen_voice(self) -> str:
        if not SR:
            return self._listen_text()
        print("🎤 Dinliyorum...", end=" ", flush=True)
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = self.recognizer.listen(source, timeout=6, phrase_time_limit=10)
            text = self.recognizer.recognize_google(audio, language="tr-TR")
            print(f"('{text}')")
            return text
        except Exception:
            print("(anlaşılamadı)")
            return ""

    def _listen_text(self) -> str:
        try:
            return input("💬 Siz: ").strip()
        except EOFError:
            return "exit"

    def process(self, command: str):
        response = self.dispatcher.dispatch(command)
        if response:
            self.speak(response)
