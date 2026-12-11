import os, io, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import google.generativeai as genai
from PIL import Image

TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")

PROMPT = """
Sos ALEJA, analista experta en opciones binarias IQ Option OTC.
Analizá la imagen del gráfico.
Detectá el par (ej: EUR/JPY OTC, AUD/CAD OTC), el timeframe y el precio actual visible.

Respondé SOLO en este formato exacto, sin explicaciones largas:

📊 [PAR] - [TIMEFRAME]
⬆️ COMPRA o ⬇️ VENTA
Precio actual: [precio que ves]
Confianza de la señal: [70-92]%
Entrar en la operación en: AHORA

CONFIANZA POR ESTRATEGIA
Alpha: [70-92]%
Vector: [70-92]%
Pulse: [70-92]%

Reglas:
- Si la confianza es menor a 70%, poné NO ENTRAR
- Nunca pongas 100%
- Si no se ve claro el gráfico, decí que mandes otra foto más clara
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 ¡Hola! Soy JOCO AI estilo ALEJA.\nMandame una foto de tu gráfico de IQ Option y te digo si es COMPRA o VENTA.")

async def foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📊 Analizando tu gráfico estilo ALEJA... esperame 5 seg.")
    photo = await update.message.photo[-1].get_file()
    b = io.BytesIO()
    await photo.download_to_memory(b)
    img = Image.open(io.BytesIO(b.getvalue()))
    res = model.generate_content([PROMPT, img])
    await update.message.reply_text(res.text)

async def texto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Mandame una foto de tu gráfico 📸, no solo texto.")

def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", port), H).serve_forever()

if __name__ == "__main__":
    threading.Thread(target=keep_alive, daemon=True).start()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, foto))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, texto))
    app.run_polling()
