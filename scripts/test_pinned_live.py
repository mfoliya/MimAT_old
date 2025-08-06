# scripts/test_pinned_live.py
# 🎯 تست کامل مسیر ۳: واکنش به پیام پین‌شده واچ‌لیست

import asyncio
import json
from telethon import TelegramClient
from telethon.tl.functions.channels import GetFullChannelRequest
from telethon.tl.types import PeerChannel
from core.reaction_engine import handle_message

# بارگذاری تنظیمات از config.json
with open("config/config.json", encoding="utf-8") as f:
    config = json.load(f)

api_id = config["api_id"]
api_hash = config["api_hash"]
session_name = config["session_name"]
channel_id = config["channel_id"]

async def main():
    async with TelegramClient(session_name, api_id, api_hash) as client:
        # دریافت اطلاعات کامل کانال (و پیام پین‌شده)
        full = await client(GetFullChannelRequest(channel=PeerChannel(channel_id)))
        pinned = full.full_chat.pinned_msg_id

        if not pinned:
            print("❌ هیچ پیام پین‌شده‌ای یافت نشد.")
            return

        msg = await client.get_messages(PeerChannel(channel_id), ids=pinned)

        print(f"\n📌 پیام پین‌شده دریافت شد:\n🆔 ID: {msg.id}\n📝 متن:\n{text_preview(msg.message)}\n")

        # اجرای واکنش کامل روی پیام پین‌شده
        await handle_message(msg, pinned_msg_id=msg.id, event_type="pinned")

def text_preview(text, limit=400):
    if not text:
        return "[بدون متن]"
    return text.strip().replace("\n", " ")[:limit] + ("..." if len(text) > limit else "")

if __name__ == "__main__":
    asyncio.run(main())
