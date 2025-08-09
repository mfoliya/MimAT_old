"""
📜 اسکریپت: test_archive_replay.py
🎯 اجرای زنده روی پیام‌های آرشیو‌شده برای تست اتصال تحلیل، سیگنال، گزارش
"""

import os
import json
import asyncio
import zipfile
import glob
import shutil
from core.reaction_engine import handle_message
from utils.token_linker import link_report_to_signal

ARCHIVE_ZIP_PATH = "archive_last_7nights.zip"
EXTRACT_DIR = "tmp_test_archive"
REBUILT_ZIP = "rebuilt_archive.zip"

connected_reports = []
failed_reports = []

# 📦 استخراج فایل‌ها
def extract_archive():
    if os.path.exists(EXTRACT_DIR):
        shutil.rmtree(EXTRACT_DIR)
    os.makedirs(EXTRACT_DIR)
    with zipfile.ZipFile(ARCHIVE_ZIP_PATH, 'r') as zip_ref:
        zip_ref.extractall(EXTRACT_DIR)
    print(f"📂 فایل‌ها استخراج شدند به: {EXTRACT_DIR}")

# 📦 بازسازی زیپ پس از پایان
def rebuild_archive():
    with zipfile.ZipFile(REBUILT_ZIP, 'w') as zipf:
        for foldername, subfolders, filenames in os.walk(EXTRACT_DIR):
            for filename in filenames:
                file_path = os.path.join(foldername, filename)
                arcname = os.path.relpath(file_path, EXTRACT_DIR)
                zipf.write(file_path, arcname)
    print(f"\n🗜️ فایل بازسازی‌شده ساخته شد: {REBUILT_ZIP}")

# ✅ کلاس پایدار برای شبیه‌سازی پیام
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

# 📌 استخراج نماد توکن از متن
def extract_token_name(text):
    import re
    match = re.search(r"#([A-Za-z0-9_]{2,20})", text)
    return match.group(1).upper() if match else None

# 🚀 اجرای کامل تست روی آرشیو
async def run_replay():
    extract_archive()
    files = sorted(glob.glob(os.path.join(EXTRACT_DIR, "**/msg_*.json"), recursive=True))
    print(f"🧪 مجموع پیام‌ها برای تست: {len(files)}")

    for file_path in files:
        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)

        msg_obj = FakeMessage(data)
        text = msg_obj.message or ""

        print(f"\n📨 پردازش پیام {msg_obj.id}...")

        # بررسی اتصال گزارش
        if "پامپ" in text and "مدت" in text:
            token = extract_token_name(text)
            if token:
                result = link_report_to_signal(token, msg_obj.id)
                if result.get("last_signal_id"):
                    connected_reports.append((token, msg_obj.id, result["last_signal_id"]))
                else:
                    failed_reports.append((token, msg_obj.id))

        await handle_message(msg_obj, event_type="replay")

    # 📊 خروجی نهایی اتصال گزارش‌ها
    print("\n📊 نتایج نهایی اتصال گزارش‌ها:")
    for token, rid, sid in connected_reports:
        print(f"✅ {token}: گزارش msg_{rid} ← سیگنال msg_{sid}")
    for token, rid in failed_reports:
        print(f"⚠️ {token}: گزارش msg_{rid} بدون سیگنال قبلی")

    rebuild_archive()
    shutil.rmtree(EXTRACT_DIR)
    print(f"\n🧹 پوشه موقت حذف شد: {EXTRACT_DIR}")

# ▶️ اجرا
if __name__ == "__main__":
    asyncio.run(run_replay())
