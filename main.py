import warnings
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import os
import tempfile
import logging
import whisper
import ffmpeg
from openai import OpenAI


os.environ["FFMPEG_ BINARY"] ="ffmpeg"  # Указываем использовать ffmpeg-python

# TOKEN|API KEY
#api_key = "sk-6b7028f48c044030bb755a6e960d6c94"    # API ключ
#base_url="https://api.deepseek.com/" # Базовый url
bot_TOKEN = "TOKEN" # TOKEN

# DEEPSEEK
#client = OpenAI(api_key=("sk-6b7028f48c044030bb755a6e960d6c94"), base_url=("https://api.deepseek.com"))

#response = client.chat.completions.create(
#    model="deepseek-base",
#    messages=[
#        {"role": "system", "content": "You are a professional text editor."},
#        {"role": "user", "content": "Hello"},
#    ],
#    stream=False
#)

#print(response.choices[0].message.content)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# установка Whisper 
model = whisper.load_model("base")
model = model.float()  # Явно используем FP32


# Приветственное сообщение
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Пожалуйста отправьте голосовое сообщение или аудиофайл.')

async def voice_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.reply_chat_action(action="typing")

        if update.message.voice:
            voice_file = await update.message.voice.get_file()
            file_extension = ".ogg"
            await update.message.reply_text("Начинаю перевод аудио в текст! 😎")
        elif update.message.audio:
            voice_file = await update.message.audio.get_file()
            file_extension = ".mp3"
        else:
            await update.message.reply_text("Пожалуйста, отправьте голосовое сообщение или аудиофайл. ✊")
            return

        with tempfile.NamedTemporaryFile(suffix=file_extension, delete=False) as temp_audio:
            temp_audio_path = temp_audio.name
        
        await voice_file.download_to_drive(temp_audio_path)
        await update.message.reply_text("50%")

        result = model.transcribe(temp_audio_path)
        text = result["text"]
        await update.message.reply_text("100%")
        
        if text.strip():
            await update.message.reply_text(f"Распознанный текст:\n\n{text}")
            
        else:
            await update.message.reply_text("Не удалось распознать текст 😭")
            
        

    except Exception as e:
        logging.error(f"Ошибка: {e}")
        await update.message.reply_text("Произошла ошибка при обработке аудио 😭")

def main():
    application = Application.builder().token(bot_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.VOICE, voice_audio))
    application.add_handler(MessageHandler(filters.AUDIO, voice_audio))

    print("Бот для распознавания аудио запущен...")
    application.run_polling()

if __name__ == "__main__":
    main()