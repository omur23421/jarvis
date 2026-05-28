"""
Yüz tanıma handler'ı.
OpenCV ile kamera açar, yüzü tanır.
"""

import os
import threading
from commands.handlers import BaseHandler

try:
    import cv2
    CV2 = True
except ImportError:
    CV2 = False


class FaceHandler(BaseHandler):
    TRIGGERS = ["yüz tanıma", "kamerayı aç", "kamera aç", "kim bu", "beni tanı"]

    def can_handle(self, command: str) -> bool:
        return any(t in command for t in self.TRIGGERS)

    def handle(self, command: str) -> str:
        if not CV2:
            return "Yüz tanıma için 'pip install opencv-python' gerekli."

        threading.Thread(target=self._run_camera, daemon=True).start()
        return "Kamera açılıyor, yüz aranıyor."

    def _run_camera(self):
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        cap = cv2.VideoCapture(0)

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (59, 130, 246), 2)
                cv2.putText(frame, "Jarvis: Merhaba!", (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (59, 130, 246), 2)

            cv2.imshow("JARVIS — Kamera", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cap.release()
        cv2.destroyAllWindows()
