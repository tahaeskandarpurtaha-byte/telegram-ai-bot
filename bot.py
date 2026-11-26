import os
import re
import requests
from flask import Flask, request
from openai import OpenAI

app = Flask(__name__)

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

TELEGRAM_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

def send_message(chat_id, text):
    requests.post(
        f"{TELEGRAM_URL}/sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=30
    )

@app.route("/", methods=["GET"])
def home():
    return "AI Telegram Bot is running!"

@app.route("/telegram-webhook", methods=["POST"])
def webhook():
    data = request.json or {}
    message = data.get("message", {})

    text = message.get("text", "")
    chat_id = message.get("chat", {}).get("id")

    if not text or not chat_id:
        return "OK"

    if not text.startswith("/ask"):
        return "OK"

    question = re.sub(r"^/ask(@\w+)?", "", text).strip()

    if not question:
        send_message(chat_id, "سؤالت را بعد از /ask بنویس.")
        return "OK"

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=question
        )

        send_message(chat_id, response.output_text)

    except Exception:
        send_message(chat_id, "خطا در ارتباط با هوش مصنوعی!")

    return "OK"

def setup_webhook():
    url = os.environ.get("RENDER_EXTERNAL_URL")

    if url:
        requests.post(
            f"{TELEGRAM_URL}/setWebhook",
            json={"url": url + "/telegram-webhook"},
            timeout=20
        )

setup_webhook()