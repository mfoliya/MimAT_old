# utils/watchlist_writer.py

import os
import json
from datetime import datetime

def save_watchlist(watchlist_data: dict, output_dir="data/watchlists") -> str:
    """
    ذخیره واچ‌لیست ساختاریافته در مسیر مشخص شده بر اساس تاریخ
    """
    date_str = watchlist_data.get("date")
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

    os.makedirs(output_dir, exist_ok=True)
    filename = f"watchlist_{date_str}.json"
    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(watchlist_data, f, ensure_ascii=False, indent=2)

    return filepath

# 🧪 تست ساده
if __name__ == "__main__":
    sample_data = {
        "date": "1403-05-11",
        "network": "Solana",
        "tokens": [
            {"name": "Ani", "status": "green", "flags": ["جزئیات", "❗️"]},
            {"name": "KORI", "status": "green", "flags": ["جزئیات"]}
        ],
        "winrate": "50%"
    }
    path = save_watchlist(sample_data)
    print(f"✅ فایل ذخیره شد: {path}")
