import os
import json
from datetime import datetime

WATCHLIST_DIR = "data/watchlists"

def save_watchlist(watchlist: dict, msg_id: int) -> str:
    """
    ذخیره واچ‌لیست به‌صورت JSON در مسیر data/watchlists/
    نام فایل بر اساس تاریخ UTC و msg_id ساخته می‌شود.
    اگر فایل از قبل وجود داشته باشد، ذخیره نمی‌شود.
    """
    if not isinstance(watchlist, dict):
        raise ValueError("❌ داده‌ی واچ‌لیست باید دیکشنری باشد")

    os.makedirs(WATCHLIST_DIR, exist_ok=True)

    timestamp = datetime.utcnow().strftime("%Y-%m-%d")
    filename = f"watchlist_{timestamp}_msg{msg_id}.json"
    filepath = os.path.join(WATCHLIST_DIR, filename)

    if os.path.exists(filepath):
        print(f"⚠️ فایل قبلاً ذخیره شده: {filepath} - عملیات انجام نشد.")
        return filepath

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(watchlist, f, ensure_ascii=False, indent=2)

    print(f"✅ واچ‌لیست ذخیره شد: {filepath}")
    return filepath
