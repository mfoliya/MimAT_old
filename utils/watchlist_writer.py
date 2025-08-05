# utils/watchlist_writer.py

import os
import json
from datetime import datetime

def save_watchlist(watchlist_data: dict, output_dir="data/watchlists", message_id: int = None) -> str:
    """
    ذخیره واچ‌لیست ساختاریافته در مسیر مشخص شده بر اساس تاریخ یا پیام
    خروجی: مسیر فایل ذخیره‌شده
    """
    date_str = watchlist_data.get("date")
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

    os.makedirs(output_dir, exist_ok=True)

    # نام‌گذاری دقیق‌تر در صورت وجود message_id
    if message_id:
        filename = f"watchlist_{date_str}_msg{message_id}.json"
    else:
        filename = f"watchlist_{date_str}.json"

    filepath = os.path.join(output_dir, filename)

    # جلوگیری از بازنویسی
    if os.path.exists(filepath):
        print(f"⚠️ فایل قبلاً ذخیره شده: {filepath} - عملیات انجام نشد.")
        return filepath

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(watchlist_data, f, ensure_ascii=False, indent=2)

    print(f"✅ واچ‌لیست ذخیره شد: {filepath}")
    return filepath
