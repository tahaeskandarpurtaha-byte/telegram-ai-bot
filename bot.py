import os
import requests
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters
from openai import OpenAI

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message

    if not message or not message.text:
        return

    if not message.text.startswith("/ask"):
        return

    question = message.text.replace("/ask", "", 1).strip()

    if not question:
        await message.reply_text("سؤالت را بعد از /ask بنویس.")
        return

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=question
        )
        await message.reply_text(response.output_text)

    except Exception:
        await message.reply_text("مشکلی در ارتباط با هوش مصنوعی پیش آمد.")

app = Application.builder().token(
    os.environ["TELEGRAM_BOT_TOKEN"]
).build()

app.add_handler(MessageHandler(filters.TEXT, answer))
app.run_polling()