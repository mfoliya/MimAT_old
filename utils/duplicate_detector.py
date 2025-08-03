# utils/duplicate_detector.py
# بررسی اینکه آیا پیام قبلاً لاگ شده یا نه (برای جلوگیری از دوباره‌کاری)

import csv
import os

LOG_PATH = "logs/messages_log.csv"

def is_duplicate(message_id):
    if not os.path.exists(LOG_PATH):
        return False

    try:
        with open(LOG_PATH, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("message_id") == str(message_id):
                    return True
    except Exception as e:
        print(f"❌ خطا در بررسی تکراری بودن پیام: {e}")
    return False
