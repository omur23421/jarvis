"""
Vetra AI - WhatsApp Bot
Twilio + Gemini AI ile çalışan WhatsApp botu.
"""
 
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import urllib.request
import json
import os
from utils.config import load_config
 
app = Flask(__name__)
config = load_config()
 
GEMINI_API_KEY = config.get("GEMINI_API_KEY", "")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
 
SYSTEM_PROMPT = """Sen Vetra AI adında Türkçe konuşan bir WhatsApp asistanısın.
Müşterilerin sorularını kısa, net ve samimi şekilde yanıtla.
Maksimum 3-4 cümle ile cevap ver.
Emoji kullanabilirsin ama abartma."""
 
# Sohbet geçmişi (telefon numarasına göre)
conversations = {}
 
 
def gemini_cevap(telefon: str, mesaj: str) -> str:
    if telefon not in conversations:
        conversations[telefon] = []
 
    conversations[telefon].append({
        "role": "user",
        "parts": [{"text": mesaj}]
    })
 
    # Son 10 mesajı tut
    if len(conversations[telefon]) > 10:
        conversations[telefon] = conversations[telefon][-10:]
 
    payload = json.dumps({
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": conversations[telefon],
        "generationConfig": {"maxOutputTokens": 200, "temperature": 0.7}
    }).encode("utf-8")
 
    url = f"{GEMINI_URL}?key={GEMINI_API_KEY}"
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
 
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            cevap = data["candidates"][0]["content"]["parts"][0]["text"].strip()
 
        conversations[telefon].append({
            "role": "model",
            "parts": [{"text": cevap}]
        })
        return cevap
    except Exception as e:
        return f"Şu an yanıt veremiyorum, lütfen tekrar deneyin. ({e})"
 
 
@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    gelen_mesaj = request.form.get("Body", "").strip()
    gonderen = request.form.get("From", "")
 
    print(f"📱 {gonderen}: {gelen_mesaj}")
 
    cevap_metni = gemini_cevap(gonderen, gelen_mesaj)
    print(f"🤖 Vetra AI: {cevap_metni}")
 
    cevap = MessagingResponse()
    cevap.message(cevap_metni)
    return str(cevap)
 
 
@app.route("/", methods=["GET"])
def index():
    return "✅ Vetra AI WhatsApp Bot çalışıyor!"
 
 
if __name__ == "__main__":
    print("🚀 Vetra AI WhatsApp Bot başlatılıyor...")
    print("📱 WhatsApp webhook: http://localhost:5000/whatsapp")
    app.run(debug=False, port=5000)