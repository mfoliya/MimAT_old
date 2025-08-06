# core/doc_writer.py
# اضافه‌کردن گزارش وضعیت زنده به انتهای PHASE1_SUMMARY.md بدون حذف قبلی

import os
import json
from datetime import datetime
from core.state_manager import load_state

SUMMARY_PATH = "docs/PHASE1_SUMMARY.md"
LOG_PATH = "logs/messages_log.csv"
WATCHLIST_DIR = "data/watchlists"
ANALYSIS_DIR = "data/token_analysis"

def count_processed_messages():
    if not os.path.exists(LOG_PATH):
        return 0
    with open(LOG_PATH, "r", encoding="utf-8") as f:
        return sum(1 for line in f) - 1  # منهای header

def latest_watchlist_file():
    if not os.path.exists(WATCHLIST_DIR):
        return "-"
    files = [f for f in os.listdir(WATCHLIST_DIR) if f.endswith(".json")]
    return max(files) if files else "-"

def count_analysis_files():
    if not os.path.exists(ANALYSIS_DIR):
        return 0
    return len([f for f in os.listdir(ANALYSIS_DIR) if f.endswith(".json")])

def build_status_section():
    state = load_state()
    count_msgs = count_processed_messages()
    latest_watchlist = latest_watchlist_file()
    analysis_count = count_analysis_files()
    latest_status = state.get("expected_watchlist_window", {}).get("status", "unknown")
    received_at = state.get("latest_watchlist", {}).get("received_at", "-")

    section = f"""## 📊 وضعیت سیستم – {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}  <!-- ✅ UTC -->

- پیام‌های پردازش‌شده: **{count_msgs}**
- آخرین واچ‌لیست دریافت‌شده: **{latest_watchlist}**
- تعداد تحلیل‌های ذخیره‌شده: **{analysis_count}**
- وضعیت واچ‌لیست امروز: **{latest_status}**
- زمان دریافت: **{received_at}**

"""
    return section

def write_summary():
    section = build_status_section()
    
    if os.path.exists(SUMMARY_PATH):
        with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
            original = f.read().strip()
    else:
        original = "# 📘 مستند فاز ۱\n\n"

    final = original + "\n\n---\n\n" + section

    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        f.write(final)

    print("📘 فایل PHASE1_SUMMARY.md با موفقیت بروزرسانی شد و محتوا حفظ گردید.")

if __name__ == "__main__":
    write_summary()
