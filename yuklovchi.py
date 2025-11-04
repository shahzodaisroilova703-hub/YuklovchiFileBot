import os
import yt_dlp
import nest_asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

# --- Bot tokeningizni shu yerga yozing ---
TOKEN = "8253020860:AAGnZ02ODy4PfO1xyBz7IFpKoUKnOq-qD0s"

# --- Silka yuborilganda video yoki audio yuklab berish ---
async def download_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text

    if "http" not in url:
        await update.message.reply_text("🎧 Iltimos, menga video yoki musiqaga silka yuboring.")
        return

    await update.message.reply_text("⏳ Yuklanmoqda, biroz kuting...")

    try:
        ydl_opts = {
            'outtmpl': 'download.%(ext)s',
            'format': 'best',
            'quiet': True
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_name = ydl.prepare_filename(info)

        if os.path.exists(file_name):
            await update.message.reply_video(video=open(file_name, "rb"))
            os.remove(file_name)
        else:
            await update.message.reply_text("😔 Yuklab bo‘lmadi, qayta urinib ko‘ring.")
    except Exception as e:
        await update.message.reply_text(f"⚠️ Xatolik: {e}")

# --- Ovozli xabar yuborilganda MP3 saqlash ---
async def voice_to_mp3(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    voice = message.voice

    if not voice:
        await message.reply_text("🎤 Iltimos, ovozli xabar yuboring.")
        return

    await message.reply_text("⏳ Ovoz qayta ishlanmoqda...")

    file = await voice.get_file()
    file_path = "voice.ogg"
    await file.download_to_drive(file_path)

    mp3_path = "voice.mp3"
    os.system(f'ffmpeg -i "{file_path}" "{mp3_path}" -y')

    if os.path.exists(mp3_path):
        await message.reply_audio(audio=open(mp3_path, "rb"), caption="🎶 Ovozli xabar MP3 shaklida")
        os.remove(file_path)
        os.remove(mp3_path)
    else:
        await message.reply_text("😔 Ovoz faylini o‘zgartirib bo‘lmadi.")

# --- Asosiy funksiya ---
async def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_media))
    app.add_handler(MessageHandler(filters.VOICE, voice_to_mp3))
    print("🤖 Bot ishga tushdi...")
    await app.run_polling()

# --- Ishga tushirish ---
if __name__ == "__main__":
    import asyncio
    nest_asyncio.apply()
    asyncio.run(main())
