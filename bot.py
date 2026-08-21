import os
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes


# =========================
# تنظیمات
# =========================

BOT_TOKEN = os.getenv("")

app = Flask(__name__)


# =========================
# صفحه اصلی Flask
# =========================

@app.route("/")
def home():
    return "Telegram Currency Bot is running!"


# =========================
# گرفتن قیمت ارزها
# =========================

def get_currency_rates():

    url = "https://api.exchangerate.host/live"

    params = {
        "access_key": os.getenv("EXCHANGE_API_KEY"),
        "currencies": "USD,EUR,GBP,AED",
        "source": "USD"
    }

    response = requests.get(url, params=params, timeout=10)

    data = response.json()

    if not data.get("success"):
        raise Exception("API error")

    quotes = data["quotes"]

    return {
        "USD": 1,
        "EUR": quotes.get("USDEUR"),
        "GBP": quotes.get("USDGBP"),
        "AED": quotes.get("USDAED")
    }


# =========================
# دستور Start
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:

        rates = get_currency_rates()

        now = datetime.now(
            ZoneInfo("Asia/Tehran")
        )

        message = f"""
🤖 سلام!

📅 تاریخ:
{now.strftime("%Y/%m/%d")}

🕐 ساعت:
{now.strftime("%H:%M")}

💰 قیمت ارزها

🇺🇸 دلار آمریکا:
1 USD

🇪🇺 یورو:
{rates["EUR"]}

🇬🇧 پوند:
{rates["GBP"]}

🇦🇪 درهم:
{rates["AED"]}

🔄 آخرین بروزرسانی:
{now.strftime("%H:%M:%S")}
"""

        await update.message.reply_text(message)

    except Exception as e:

        print("ERROR:", e)

        await update.message.reply_text(
            "❌ دریافت قیمت‌ها با خطا مواجه شد."
        )


# =========================
# اجرای Bot
# =========================

def run_bot():

    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(
        CommandHandler("start", start)
    )

    application.run_polling()


# =========================
# Main
# =========================

if __name__ == "__main__":
    run_bot()