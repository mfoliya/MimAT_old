# utils/full_test_runner.py

"""
🧪 اجرای تست end-to-end برای فاز ۱
📌 بررسی اتصال تمام ماژول‌های اصلی:
    - classifier
    - filter
    - state updater
    - version tracker
    - writer
"""

import sys
import os
import json
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.message_classifier import classify_message_type
from utils.irrelevant_filter import is_irrelevant_message
from utils.watchlist_writer import save_watchlist
from utils.version_tracker import compare_watchlists
from utils.watchlist_diff_checker import generate_watchlist_diff
from utils.token_state_updater import update_token_state


def simulate_watchlist_message():
    """ پیام تستی شبیه واچ‌لیست واقعی """
    return {
        "date": "1403-05-12",
        "network": "Solana",
        "tokens": [
            {"name": "ZORO", "status": "green", "flags": ["🚀", "🔒"]},
            {"name": "PEPI", "status": "yellow", "flags": ["👀"]},
            {"name": "KORI", "status": "green", "flags": []}
        ],
        "winrate": "57%"
    }


def full_test_run():
    print("\n🚀 شروع تست کامل سیستم")

    # ۱. دریافت پیام ساختگی
    message_text = "🔍 واچ‌لیست امروز | فرصت‌های سبز جدید"
    print(f"\n📥 پیام دریافتی: {message_text}")

    # ۲. فیلتر پیام‌های بی‌ربط
    if is_irrelevant_message(message_text):
        print("⛔️ پیام بی‌ربط تشخیص داده شد. تست متوقف شد.")
        return

    # ۳. طبقه‌بندی پیام
    msg_type = classify_message_type(message_text)
    print(f"🔍 نوع پیام: {msg_type}")

    if msg_type != "watchlist":
        print("⚠️ پیام تستی باید از نوع watchlist باشد.")
        return

    # ۴. شبیه‌سازی دریافت واچ‌لیست
    new_watchlist = simulate_watchlist_message()

    # ۵. ذخیره واچ‌لیست
    saved_path = save_watchlist(new_watchlist)
    print(f"💾 واچ‌لیست ذخیره شد: {saved_path}")

    # ۶. بروزرسانی state
    result = update_token_state(new_watchlist)
    print(f"📊 نتیجه به‌روزرسانی state:\n{json.dumps(result, ensure_ascii=False, indent=2)}")

    # ۷. بررسی تفاوت با نسخه قبلی (اگر وجود داشت)
    if result.get("changes"):
        print("📌 تفاوت نسخه جدید با قبلی:")
        detailed_diff = generate_watchlist_diff(
            result["changes"].get("prev_watchlist", {}),
            new_watchlist
        )
        print(json.dumps(detailed_diff, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    full_test_run()
