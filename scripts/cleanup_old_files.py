# scripts/cleanup_old_files.py

"""
✂️ اسکریپت: cleanup_old_files.py
📌 پاک‌سازی فایل‌ها و پوشه‌های قدیمی‌تر از تعداد روز مشخص
"""

import os
import time
from datetime import datetime, timedelta

# مسیرهایی که باید بررسی شوند
TARGET_PATHS = [
    "data/watchlists",
    "logs",
    "backups"
]

# سن مجاز فایل‌ها (بر حسب روز)
MAX_AGE_DAYS = 7

def is_old(file_path, max_age_days):
    """ بررسی می‌کند آیا فایل یا پوشه قدیمی‌تر از حد مجاز است؟ """
    file_mtime = os.path.getmtime(file_path)
    file_age = datetime.now() - datetime.fromtimestamp(file_mtime)
    return file_age > timedelta(days=max_age_days)

def cleanup_old_files():
    print(f"🧹 شروع پاکسازی فایل‌ها و پوشه‌های قدیمی‌تر از {MAX_AGE_DAYS} روز...\n")

    for folder in TARGET_PATHS:
        if not os.path.exists(folder):
            print(f"⚠️ مسیر وجود ندارد: {folder}")
            continue

        for filename in os.listdir(folder):
            full_path = os.path.join(folder, filename)
            try:
                if is_old(full_path, MAX_AGE_DAYS):
                    if os.path.isfile(full_path):
                        os.remove(full_path)
                        print(f"🗑 فایل حذف شد: {full_path}")
                    elif os.path.isdir(full_path):
                        import shutil
                        shutil.rmtree(full_path)
                        print(f"🗑 پوشه حذف شد: {full_path}")
            except Exception as e:
                print(f"❌ خطا در حذف {full_path}: {e}")

    print("\n✅ پاکسازی کامل شد.")

if __name__ == "__main__":
    cleanup_old_files()
