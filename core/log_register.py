# core/log_register.py

import csv
import os
from datetime import datetime

LOG_PATH = "logs/messages_log.csv"

# اگر فایل وجود ندارد، هدر را بنویس
if not os.path.exists(LOG_PATH):
    with open(LOG_PATH, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "timestamp",
            "message_id",
            "event_type",
            "classification",
            "summary"
        ])

# تابع ثبت لاگ
def register_log(message_id, event_type, classification, summary=""):
    with open(LOG_PATH, mode="a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            datetime.utcnow().isoformat(),
            message_id,
            event_type,
            classification,
            summary.strip().replace("\n", " ")[:200]  # فقط ۲۰۰ کاراکتر اول
        ])
    print(f"📝 لاگ ثبت شد: {message_id} / {classification}")
