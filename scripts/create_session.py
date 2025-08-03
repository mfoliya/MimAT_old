from telethon.sync import TelegramClient
import json

with open("config/config.json") as f:
    config = json.load(f)

with TelegramClient(config["session_name"], config["api_id"], config["api_hash"]) as client:
    print("✅ اتصال برقرار شد و session ساخته شد.")
