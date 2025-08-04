# scripts/test_pinned_live.py
# اجرای زنده بررسی پیام پین‌شده از کانال

import asyncio
import json
from telethon import TelegramClient
from bots.pinned_message_manager import handle_pinned_message

# بارگذاری config
with open("config/config.json") as f:
    config = json.load(f)

api_id = config["api_id"]
api_hash = config["api_hash"]
session_name = config["session_name"]
channel_id = config["channel_id"]

async def main():
    async with TelegramClient(session_name, api_id, api_hash) as client:
        await handle_pinned_message(client, channel_id)

if __name__ == "__main__":
    asyncio.run(main())
