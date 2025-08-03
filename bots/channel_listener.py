# bots/channel_listener.py
# شنود پیام‌های جدید یا ویرایش‌شده از کانال و گروه تستی + ذخیره + واکنش

import os
import json
from datetime import datetime, date
from telethon import TelegramClient, events
from core.reaction_engine import handle_message

# بارگذاری تنظیمات
with open("config/config.json") as f:
    config = json.load(f)

api_id = config["api_id"]
api_hash = config["api_hash"]
channel_id = config["channel_id"]
chat_id = config["chat_id"]
session_name = config["session_name"]

RAW_DIR = "data/raw_messages"
os.makedirs(RAW_DIR, exist_ok=True)

# JSON serializer برای datetime
def json_serial(obj):
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")

# پاکسازی کامل ساختارهای غیرداچس JSON مثل bytes
def sanitize_for_json(obj):
    if isinstance(obj, (bytes, bytearray)):
        return f"<{type(obj).__name__} removed>"
    elif isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [sanitize_for_json(item) for item in obj]
    elif isinstance(obj, tuple):
        return tuple(sanitize_for_json(item) for item in obj)
    else:
        return obj

# ذخیره پیام به فایل JSON
def save_raw_message(event, event_type):
    try:
        msg = event.message.to_dict()
        clean_msg = sanitize_for_json(msg)
        clean_msg["event_type"] = event_type
        clean_msg["saved_at"] = datetime.utcnow().isoformat()
        msg_id = clean_msg["id"]
        filename = os.path.join(RAW_DIR, f"msg_{msg_id}.json")
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(clean_msg, f, ensure_ascii=False, indent=2, default=json_serial)
        print(f"💾 پیام {event_type} ذخیره شد: {msg_id}")
    except Exception as e:
        print(f"❌ خطا در ذخیره پیام {event_type}: {e}")

# کلاینت Telethon
client = TelegramClient(session_name, api_id, api_hash)

@client.on(events.NewMessage(chats=[channel_id, chat_id]))
async def new_message_handler(event):
    save_raw_message(event, "new")
    await handle_message(event.message, event_type="new")

@client.on(events.MessageEdited(chats=[channel_id, chat_id]))
async def edited_message_handler(event):
    if not event.message.text:
        return
    save_raw_message(event, "edited")
    await handle_message(event.message, event_type="edited")

def main():
    print("🤖 channel_listener.py فعال شد. منتظر پیام‌های کانال و گروه تستی هستم...")
    with client:
        client.run_until_disconnected()

if __name__ == "__main__" or __name__ == "bots.channel_listener":
    main()
