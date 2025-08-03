# scripts/file_backup.py

"""
📦 اسکریپت: file_backup.py
📌 شرح: پشتیبان‌گیری ساختارمند از فایل‌های حساس پروژه
✅ وظایف:
    - ساخت فولدر تاریخ‌دار
    - کپی فایل‌های state، واچ‌لیست و لاگ
    - گزارش نتیجه
"""

import os
import shutil
from datetime import datetime

# مسیرهای اصلی
FILES_TO_BACKUP = [
    "data/state/db_state.json",
]
FOLDER_TO_BACKUP = [
    "data/watchlists",
    "logs"
]

# مسیر خروجی
now_str = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_dir = os.path.join("backups", now_str)
os.makedirs(backup_dir, exist_ok=True)

print(f"🚀 شروع بکاپ‌گیری در مسیر: {backup_dir}")

# بکاپ فایل‌ها
for file_path in FILES_TO_BACKUP:
    if os.path.exists(file_path):
        dest = os.path.join(backup_dir, os.path.basename(file_path))
        shutil.copy(file_path, dest)
        print(f"✅ فایل ذخیره شد: {file_path}")
    else:
        print(f"⚠️ فایل یافت نشد: {file_path}")

# بکاپ پوشه‌ها
for folder_path in FOLDER_TO_BACKUP:
    if os.path.exists(folder_path):
        dest = os.path.join(backup_dir, os.path.basename(folder_path))
        shutil.copytree(folder_path, dest)
        print(f"📁 پوشه ذخیره شد: {folder_path}")
    else:
        print(f"⚠️ پوشه یافت نشد: {folder_path}")

print("🎉 عملیات بکاپ‌گیری کامل شد.")
