"""
JARVIS - Kişisel Yapay Zeka Asistanı
Sesli ve yazılı komutlarla çalışan akıllı masaüstü asistan.
"""

import sys
from core.assistant import Assistant


def main():
    print("=" * 50)
    print("  🤖 JARVIS - Kişisel AI Asistanı")
    print("=" * 50)
    print("Çıkmak için 'çıkış' veya 'exit' yazın.\n")

    assistant = Assistant()
    assistant.greet()

    while True:
        try:
            # Sesli veya yazılı komut al
            command = assistant.listen()

            if not command:
                continue

            if command.lower() in ["çıkış", "exit", "kapat", "bye", "güle güle"]:
                assistant.speak("Görüşürüz! İyi günler.")
                print("👋 Görüşürüz!")
                sys.exit(0)

            # Komutu işle
            assistant.process(command)

        except KeyboardInterrupt:
            assistant.speak("Görüşürüz!")
            print("\n👋 Görüşürüz!")
            sys.exit(0)


if __name__ == "__main__":
    main()
