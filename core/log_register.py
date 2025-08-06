# core/log_register.py

"""
📦 ماژول: log_register.py
📌 شرح: ثبت تمام رویدادهای مهم سیستم در فایل CSV جهت رهگیری و دیباگ
📁 خروجی: logs/messages_log.csv
"""

import csv
import os
from datetime import datetime

LOG_PATH = "logs/messages_log.csv"
FIELDNAMES = [
    "timestamp",        # زمان UTC
    "message_id",       # ID پیام (در صورت وجود)
    "event_type",       # نوع رویداد (مثلاً: watchlist_saved، state_updated)
    "classification",   # طبقه‌بندی پیام (مثلاً: watchlist / analysis / pump_report)
    "summary"           # خلاصه‌ای از محتوا یا عملیات
]

def ensure_log_file_exists():
    """
    بررسی و ایجاد فایل لاگ با هدر در صورت عدم وجود
    """
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    if not os.path.exists(LOG_PATH):
        with open(LOG_PATH, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()

def register_log(message_id: int, event_type: str, classification: str, summary: str = ""):
    """
    ثبت یک خط لاگ در فایل CSV

    Args:
        message_id (int): شناسه پیام
        event_type (str): نوع عملیات انجام‌شده
        classification (str): نوع یا دسته‌بندی پیام
        summary (str): توضیح یا خلاصه حداکثر ۲۰۰ کاراکتر
    """
    ensure_log_file_exists()

    with open(LOG_PATH, mode="a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow({
            "timestamp": datetime.utcnow().isoformat(),
            "message_id": message_id,
            "event_type": event_type,
            "classification": classification,
            "summary": summary.strip().replace("\n", " ")[:200]
        })

    print(f"📝 لاگ ثبت شد: {event_type} / {classification} / msg_id={message_id}")
