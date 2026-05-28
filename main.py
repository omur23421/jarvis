"""
JARVIS - Kişisel Yapay Zeka Asistanı
Sesli ve yazılı komutlarla çalışan akıllı masaüstü asistan.
"""

import sys
import argparse


def main():
    parser = argparse.ArgumentParser(description="JARVIS AI Asistanı")
    parser.add_argument("--gui", action="store_true", help="Masaüstü arayüzü ile aç")
    args = parser.parse_args()

    if args.gui:
        # GUI modu
        try:
            from gui import JarvisGUI
            print("🖥️  JARVIS GUI başlatılıyor...")
            app = JarvisGUI()
            app.run()
        except ImportError as e:
            print(f"GUI için 'pip install customtkinter' gerekli: {e}")
            print("Normal modda başlatılıyor...")
            _run_terminal()
    else:
        _run_terminal()


def _run_terminal():
    from core.assistant import Assistant

    print("=" * 50)
    print("  🤖 JARVIS - Kişisel AI Asistanı")
    print("=" * 50)
    print("GUI için: python main.py --gui")
    print("Çıkmak için 'çıkış' veya 'exit' yazın.\n")

    assistant = Assistant()
    assistant.greet()

    while True:
        try:
            command = assistant.listen()
            if not command:
                continue
            if command.lower() in ["çıkış", "exit", "kapat", "bye", "güle güle"]:
                assistant.speak("Görüşürüz! İyi günler.")
                print("👋 Görüşürüz!")
                sys.exit(0)
            assistant.process(command)
        except KeyboardInterrupt:
            assistant.speak("Görüşürüz!")
            print("\n👋 Görüşürüz!")
            sys.exit(0)


if __name__ == "__main__":
    main()
