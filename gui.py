"""
JARVIS - Masaüstü GUI Arayüzü
CustomTkinter ile modern, animasyonlu arayüz.
"""

import tkinter as tk
import threading
import datetime
import queue
import sys
import os

try:
    import customtkinter as ctk
    CTK = True
except ImportError:
    CTK = False

from core.assistant import Assistant


class JarvisGUI:
    def __init__(self):
        if CTK:
            ctk.set_appearance_mode("dark")
            ctk.set_default_color_theme("blue")
            self.root = ctk.CTk()
        else:
            self.root = tk.Tk()

        self.root.title("JARVIS — Kişisel AI Asistanı")
        self.root.geometry("900x650")
        self.root.resizable(True, True)
        self.root.configure(bg="#0a0f1e")

        self.assistant = Assistant(gui_mode=True)
        self.message_queue = queue.Queue()
        self.listening = False

        self._build_ui()
        self._start_clock()
        self._process_queue()

    def _build_ui(self):
        # ── Header ──────────────────────────────────────
        header = tk.Frame(self.root, bg="#0a0f1e")
        header.pack(fill="x", padx=20, pady=(20, 0))

        tk.Label(
            header, text="⚡ JARVIS",
            font=("Helvetica", 28, "bold"),
            fg="#3b82f6", bg="#0a0f1e"
        ).pack(side="left")

        self.clock_label = tk.Label(
            header, text="",
            font=("Helvetica", 14),
            fg="#7ea3cc", bg="#0a0f1e"
        )
        self.clock_label.pack(side="right")

        # ── Status bar ──────────────────────────────────
        self.status_frame = tk.Frame(self.root, bg="#0d1829", height=40)
        self.status_frame.pack(fill="x", padx=20, pady=10)
        self.status_frame.pack_propagate(False)

        self.status_dot = tk.Label(
            self.status_frame, text="●",
            font=("Helvetica", 12),
            fg="#22c55e", bg="#0d1829"
        )
        self.status_dot.pack(side="left", padx=10)

        self.status_label = tk.Label(
            self.status_frame, text="Hazır — Mikrofona basın veya yazın",
            font=("Helvetica", 11),
            fg="#7ea3cc", bg="#0d1829"
        )
        self.status_label.pack(side="left")

        # ── Chat area ───────────────────────────────────
        chat_frame = tk.Frame(self.root, bg="#0a0f1e")
        chat_frame.pack(fill="both", expand=True, padx=20, pady=5)

        self.chat_display = tk.Text(
            chat_frame,
            bg="#0d1829",
            fg="#e2e8f0",
            font=("Helvetica", 11),
            wrap="word",
            state="disabled",
            relief="flat",
            padx=16,
            pady=16,
            cursor="arrow",
            insertbackground="#3b82f6",
        )
        scrollbar = tk.Scrollbar(chat_frame, command=self.chat_display.yview, bg="#0d1829")
        self.chat_display.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.chat_display.pack(fill="both", expand=True)

        # Tags
        self.chat_display.tag_configure("user", foreground="#60a5fa", font=("Helvetica", 11, "bold"))
        self.chat_display.tag_configure("jarvis", foreground="#22c55e", font=("Helvetica", 11, "bold"))
        self.chat_display.tag_configure("system", foreground="#f59e0b", font=("Helvetica", 10, "italic"))
        self.chat_display.tag_configure("text", foreground="#e2e8f0", font=("Helvetica", 11))
        self.chat_display.tag_configure("time", foreground="#475569", font=("Helvetica", 9))

        # ── Input area ──────────────────────────────────
        input_frame = tk.Frame(self.root, bg="#0a0f1e")
        input_frame.pack(fill="x", padx=20, pady=(5, 20))

        self.input_entry = tk.Entry(
            input_frame,
            bg="#0d1829",
            fg="#e2e8f0",
            font=("Helvetica", 12),
            relief="flat",
            insertbackground="#3b82f6",
        )
        self.input_entry.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 10))
        self.input_entry.bind("<Return>", self._on_enter)

        self.mic_btn = tk.Button(
            input_frame,
            text="🎤",
            font=("Helvetica", 16),
            bg="#1e3a5f",
            fg="white",
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            command=self._toggle_listen,
            activebackground="#2563eb",
        )
        self.mic_btn.pack(side="right")

        send_btn = tk.Button(
            input_frame,
            text="Gönder →",
            font=("Helvetica", 11, "bold"),
            bg="#2563eb",
            fg="white",
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
            command=self._send_text,
            activebackground="#3b82f6",
        )
        send_btn.pack(side="right", padx=(0, 10))

        # Welcome message
        self._add_message("system", "JARVIS", "Merhaba! Sesli veya yazılı komut verebilirsiniz.")

    def _start_clock(self):
        def update():
            now = datetime.datetime.now()
            self.clock_label.config(text=now.strftime("%A, %d %B %Y  |  %H:%M:%S"))
            self.root.after(1000, update)
        update()

    def _add_message(self, msg_type, sender, text):
        self.chat_display.config(state="normal")
        now = datetime.datetime.now().strftime("%H:%M")

        if msg_type == "user":
            self.chat_display.insert("end", f"\n  [{now}]  ", "time")
            self.chat_display.insert("end", f"Siz: ", "user")
            self.chat_display.insert("end", f"{text}\n", "text")
        elif msg_type == "jarvis":
            self.chat_display.insert("end", f"\n  [{now}]  ", "time")
            self.chat_display.insert("end", f"Jarvis: ", "jarvis")
            self.chat_display.insert("end", f"{text}\n", "text")
        else:
            self.chat_display.insert("end", f"\n  ⚡ {text}\n", "system")

        self.chat_display.config(state="disabled")
        self.chat_display.see("end")

    def _set_status(self, text, color="#7ea3cc", dot="#22c55e"):
        self.status_label.config(text=text, fg=color)
        self.status_dot.config(fg=dot)

    def _on_enter(self, event):
        self._send_text()

    def _send_text(self):
        text = self.input_entry.get().strip()
        if not text:
            return
        self.input_entry.delete(0, "end")
        self._add_message("user", "Siz", text)
        threading.Thread(target=self._process_command, args=(text,), daemon=True).start()

    def _toggle_listen(self):
        if self.listening:
            return
        self.listening = True
        self.mic_btn.config(bg="#dc2626", text="⏹")
        self._set_status("Dinliyorum...", "#60a5fa", "#3b82f6")
        threading.Thread(target=self._listen_voice, daemon=True).start()

    def _listen_voice(self):
        command = self.assistant._listen_voice()
        self.listening = False
        self.mic_btn.config(bg="#1e3a5f", text="🎤")
        if command:
            self.message_queue.put(("user_msg", command))
            self._process_command(command)
        else:
            self._set_status("Hazır", "#7ea3cc", "#22c55e")

    def _process_command(self, command):
        self._set_status("İşleniyor...", "#f59e0b", "#f59e0b")
        response = self.assistant.dispatcher.dispatch(command)
        self.message_queue.put(("jarvis_msg", response))
        self.assistant.speak(response)
        self._set_status("Hazır — Mikrofona basın veya yazın", "#7ea3cc", "#22c55e")

    def _process_queue(self):
        try:
            while True:
                item = self.message_queue.get_nowait()
                if item[0] == "user_msg":
                    self._add_message("user", "Siz", item[1])
                elif item[0] == "jarvis_msg":
                    self._add_message("jarvis", "Jarvis", item[1])
        except queue.Empty:
            pass
        self.root.after(100, self._process_queue)

    def run(self):
        self.root.mainloop()


def main():
    app = JarvisGUI()
    app.run()


if __name__ == "__main__":
    main()
