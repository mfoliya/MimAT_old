# scripts/fetch_last_message.py

from telethon.sync import TelegramClient
from telethon.tl.functions.messages import GetHistoryRequest
import json

# بارگذاری config
with open("config/config.json", encoding="utf-8") as f:
    config = json.load(f)

api_id = config["api_id"]
api_hash = config["api_hash"]
session_name = config["session_name"]
channel_id = config["channel_id"]

client = TelegramClient(session_name, api_id, api_hash)

with client:
    entity = client.get_entity(channel_id)
    history = client(GetHistoryRequest(
        peer=entity,
        limit=1,
        offset_date=None,
        offset_id=0,
        max_id=0,
        min_id=0,
        add_offset=0,
        hash=0
    ))

    if history.messages:
        msg = history.messages[0]
        print("\n📬 آخرین پیام:")
        print("🆔 ID:", msg.id)
        print("📅 تاریخ (UTC):", msg.date.isoformat())
        print("📝 متن:\n", msg.message[:500])
    else:
        print("⚠️ هیچ پیامی یافت نشد.")
