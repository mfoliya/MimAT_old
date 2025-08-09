# bots/message_sender_bot.py

import os
import json
from telethon import TelegramClient

# مسیر config و state
CONFIG_PATH = "config/config_bot.json"
PIN_STATE_PATH = "data/state/pin_state.json"

# بارگذاری تنظیمات
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = json.load(f)

BOT_TOKEN = config.get("bot_token")
CHAT_ID = config.get("chat_id")
API_ID = config.get("api_id")
API_HASH = config.get("api_hash")
SESSION_NAME = config.get("session_name")

# ساخت کلاینت تلگرام با session
client = TelegramClient(SESSION_NAME, API_ID, API_HASH)


def format_message(message_type: str, content: str, extra: dict = None) -> str:
    """
    قالب‌بندی متن بر اساس نوع پیام
    """
    if extra is None:
        extra = {}

    if message_type == "watchlist":
        return f"📌 واچ‌لیست امروز – {extra.get('date', '')}\n{content}"

    elif message_type == "watchlist_report":
        return f"📊 گزارش عملکرد واچ‌لیست – {extra.get('date', '')}\n{content}"

    elif message_type == "pump_signal":
        symbol = extra.get("symbol", "")
        return f"🚀 سیگنال پامپ – #{symbol}\n{content}"

    elif message_type == "pump_report":
        symbol = extra.get("symbol", "")
        return f"📈 گزارش پامپ – #{symbol}\n{content}"

    elif message_type == "token_analysis":
        symbol = extra.get("symbol", "")
        return f"📝 تحلیل توکن – #{symbol}\n{content}"

    else:
        return content


async def send_message(message_type: str, content: str, extra: dict = None,
                       reply_to_id: int = None, pin: bool = False, is_edit: bool = False) -> int | None:
    """
    ارسال پیام به گروه تستی + قالب‌بندی بر اساس نوع پیام
    - جلوگیری از ارسال پیام ویرایش‌شده
    - پین/آنپین خودکار برای واچ‌لیست
    """
    if is_edit:
        print(f"⏩ پیام ویرایش‌شده ({message_type}) ارسال نشد.")
        return None

    try:
        text = format_message(message_type, content, extra)

        async with client:
            # ارسال پیام
            if reply_to_id:
                msg = await client.send_message(CHAT_ID, text, reply_to=reply_to_id)
            else:
                msg = await client.send_message(CHAT_ID, text)

            print(f"📤 پیام ارسال شد: {text[:60]}... (ID: {msg.id})")

            # اگر پیام واچ‌لیست است و باید پین شود
            if pin and message_type == "watchlist":
                # آنپین پیام قبلی
                if os.path.exists(PIN_STATE_PATH):
                    with open(PIN_STATE_PATH, "r") as f:
                        prev = json.load(f)
                        prev_id = prev.get("message_id")
                        if prev_id:
                            await client.unpin_message(CHAT_ID, prev_id)
                            print(f"📌 پیام قبلی آنپین شد: {prev_id}")

                # پین پیام جدید
                await client.pin_message(CHAT_ID, msg.id, notify=False)
                print(f"📌 پیام جدید پین شد: {msg.id}")

                # ذخیره وضعیت پین
                os.makedirs(os.path.dirname(PIN_STATE_PATH), exist_ok=True)
                with open(PIN_STATE_PATH, "w") as f:
                    json.dump({"message_id": msg.id}, f)

            return msg.id

    except Exception as e:
        print(f"❌ خطا در ارسال پیام یا پین: {e}")
        return None
