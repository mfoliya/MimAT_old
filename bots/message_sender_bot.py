# bots/message_sender_bot.py

import json
import os
from telethon import TelegramClient

# بارگذاری تنظیمات
with open("config/config_bot.json") as f:  
    config = json.load(f)

BOT_TOKEN = config["bot_token"]
CHAT_ID = config["chat_id"]
API_ID = config["api_id"]
API_HASH = config["api_hash"]
SESSION_NAME = config["session_name"]
PIN_STATE_PATH = "data/state/pin_state.json"

client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

# حذف client.start(...) برای جلوگیری از تداخل با asyncio.run

async def send_message(text, reply_to_id=None, pin=False):
    try:
        async with client:
            msg = await client.send_message(
                CHAT_ID, text, reply_to=reply_to_id
            ) if reply_to_id else await client.send_message(
                CHAT_ID, text
            )
            print(f"📤 پیام ارسال شد: {text[:60]}...")

            if pin:
                # آنپین قبلی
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

                os.makedirs(os.path.dirname(PIN_STATE_PATH), exist_ok=True)
                with open(PIN_STATE_PATH, "w") as f:
                    json.dump({"message_id": msg.id}, f)

            return msg.id

    except Exception as e:
        print(f"❌ خطا در ارسال پیام یا پین: {e}")
        return None
