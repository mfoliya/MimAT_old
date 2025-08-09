"""
📜 اسکریپت: test_archive_signals_only.py
🎯 استخراج و پردازش فقط پیام‌های سیگنال از آرشیو
"""

import os
import json
import asyncio
import zipfile
import glob
import shutil
from core.reaction_engine import handle_message
from utils.message_classifier import classify_message_type

ARCHIVE_ZIP_PATH = "archive_last_7nights.zip"
EXTRACT_DIR = "tmp_test_archive_signals"

# 📦 استخراج فایل‌ها از zip
def extract_archive():
    if os.path.exists(EXTRACT_DIR):
        shutil.rmtree(EXTRACT_DIR)
    os.makedirs(EXTRACT_DIR)
    with zipfile.ZipFile(ARCHIVE_ZIP_PATH, 'r') as zip_ref:
        zip_ref.extractall(EXTRACT_DIR)
    print(f"📂 فایل‌ها استخراج شدند به: {EXTRACT_DIR}")

# ✅ کلاس امن برای پیام‌های تستی با مسیرهای مختلف متن
class FakeMessage:
    def __init__(self, data):
        self.id = data.get("id")
        self.date = data.get("date")
        self.message = (
            data.get("message") or
            data.get("text") or
            data.get("raw_data", {}).get("message")
        )
        self.to_dict = lambda: data

# 🚀 اجرای تست فقط برای پیام‌های سیگنال
async def run_signals_only():
    extract_archive()
    files = sorted(glob.glob(os.path.join(EXTRACT_DIR, "**/msg_*.json"), recursive=True))
    print(f"🧪 مجموع پیام‌ها در آرشیو: {len(files)}")

    count = 0
    for file_path in files:
        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)

        msg_obj = FakeMessage(data)
        text = msg_obj.message or ""
        msg_type = classify_message_type(text)

        if msg_type == "signal":
            print(f"\n📡 سیگنال msg_{msg_obj.id} در حال پردازش...")
            await handle_message(msg_obj, event_type="signal_only")
            count += 1

    print(f"\n✅ مجموع سیگنال‌های پردازش‌شده: {count}")
    shutil.rmtree(EXTRACT_DIR)
    print(f"🧹 پوشه موقت حذف شد: {EXTRACT_DIR}")

# ▶️ اجرای اصلی
if __name__ == "__main__":
    asyncio.run(run_signals_only())
