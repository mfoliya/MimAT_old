# core/phase1_logger.py
# ثبت لاگ پیام‌های دریافتی و وضعیت روزانه واچ‌لیست

import os
import json
import csv
from datetime import datetime
from core.state_manager import load_state

# مسیر فایل‌های لاگ
JSONL_LOG_PATH = "logs/message_log.jsonl"
CSV_LOG_PATH = "logs/daily_status_log.csv"

# اطمینان از وجود پوشه لاگ
os.makedirs(os.path.dirname(JSONL_LOG_PATH), exist_ok=True)
os.makedirs(os.path.dirname(CSV_LOG_PATH), exist_ok=True)

# -------------------------------
# 📝 ثبت پیام در message_log.jsonl (هر خط یک لاگ کامل)

def log_message(entry):
    if not isinstance(entry, dict):
        print("❌ log_message: entry دیکشنری نیست:", entry)
        return

    # 🛡 جلوگیری از خطای datetime → تبدیل به رشته
    for key, value in entry.items():
        if isinstance(value, datetime):
            entry[key] = value.isoformat()

    if "timestamp" not in entry:
        entry["timestamp"] = datetime.utcnow().isoformat()

    with open(JSONL_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")  # ✅ اصلاح‌شده

    print(f"📝 لاگ ثبت شد: {entry.get('msg_id')} / {entry.get('msg_type')}")

# -------------------------------
# 📊 ثبت وضعیت روزانه در CSV

CSV_HEADERS = ["date", "status", "received_at"]

def init_daily_log_file():
    if not os.path.exists(CSV_LOG_PATH):
        with open(CSV_LOG_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)

def log_daily_status():
    init_daily_log_file()
    state = load_state()

    status_info = state.get("expected_watchlist_window", {})
    latest = state.get("latest_watchlist", {})

    row = [
        datetime.utcnow().date().isoformat(),
        status_info.get("status", "unknown"),
        latest.get("received_at", "-")
    ]

    with open(CSV_LOG_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(row)

    print(f"📆 وضعیت روزانه واچ‌لیست ثبت شد: {row}")
