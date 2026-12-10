import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai
from PIL import Image
import io

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_KEY = os.environ.get("GEMINI_KEY")

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 ¡Hola! Soy JOCO AI 🇸🇻\n\nMandame captura de tu gráfico y te digo qué se ve.\n\n⚠️ Solo es educativo, no es señal segura. Probá en Demo.")

async def analizar_foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📊 Analizando tu gráfico, esperame un toque...")
    foto = await update.message.photo[-1].get_file()
    datos = await foto.download_as_bytearray()
    imagen = Image.open(io.BytesIO(datos))
    prompt = "Sos un experto en trading. Analizá este gráfico. Decime: 1. Tendencia, 2. Soporte y resistencia, 3. Si está en sobrecompra o sobreventa, 4. Qué se ve en general. Hablá simple, como salvadoreño, en español. Al final agregá: Solo es educativo, no es señal segura, probá en Demo."
    try:
        respuesta = model.generate_content([prompt, imagen])
        await update.message.reply_text(respuesta.text)
    except Exception as e:
        await update.message.reply_text("Mano, hubo un error. Mandame otra vez la foto.")

app = Application.builder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.PHOTO, analizar_foto))
app.run_polling()
