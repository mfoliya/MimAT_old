import os
import json
from datetime import datetime

def save_watchlist(watchlist_data: dict, output_dir: str = "data/watchlists", message_id: int = None) -> str:
    """
    ذخیره واچ‌لیست ساختاریافته در مسیر مشخص‌شده بر اساس تاریخ یا پیام.

    پارامترها:
        watchlist_data (dict): دیکشنری حاوی واچ‌لیست ساختاریافته با کلیدهای زیر:
            - "date": تاریخ میلادی واچ‌لیست (YYYY-MM-DD)
            - "tokens": لیست توکن‌ها با ساختار [{"token": ..., "risk_level": ..., "tags": [...]}, ...]
            - "source_msg_id": (اختیاری) شناسه پیام منبع

        output_dir (str): مسیر پوشه ذخیره‌سازی فایل واچ‌لیست (پیش‌فرض: data/watchlists)

        message_id (int): آی‌دی پیام (برای دقیق‌تر کردن نام فایل)

    خروجی:
        str: مسیر کامل فایل ذخیره‌شده
    """
    # تاریخ از دیتای ورودی
    date_str = watchlist_data.get("date")
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

    # اطمینان از وجود پوشه
    os.makedirs(output_dir, exist_ok=True)

    # نام‌گذاری فایل بر اساس تاریخ و msg_id
    if message_id:
        filename = f"watchlist_{date_str}_msg{message_id}.json"
    else:
        filename = f"watchlist_{date_str}.json"

    filepath = os.path.join(output_dir, filename)

    # اگر فایل از قبل وجود داشته باشد، هشدار داده و چیزی ذخیره نمی‌شود
    if os.path.exists(filepath):
        print(f"⚠️ فایل قبلاً ذخیره شده: {filepath} - عملیات انجام نشد.")
        return filepath

    # ذخیره فایل JSON با فرمت مناسب
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(watchlist_data, f, ensure_ascii=False, indent=2)

    print(f"✅ واچ‌لیست ذخیره شد: {filepath}")
    return filepath
