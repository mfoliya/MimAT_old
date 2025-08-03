# utils/token_state_updater.py

"""
📦 ماژول: token_state_updater.py
📌 شرح: به‌روزرسانی وضعیت مرکزی سیستم پس از دریافت واچ‌لیست جدید
✅ وظایف:
    - بررسی تفاوت واچ‌لیست جدید با نسخه قبلی (مقایسه محتوایی)
    - ثبت نسخه جدید در state (db_state.json)
    - تغییر وضعیت "expected_watchlist_window" به حالت "received"
    - شمارش توکن‌ها و ذخیره ساختار کامل واچ‌لیست در state
🧩 وابسته به:
    - core/state_manager.py
    - utils/version_tracker.py
📁 خروجی:
    - به‌روزرسانی ساختاری در data/state/db_state.json
"""

import os
import json
from datetime import datetime
from core.state_manager import load_state, save_state
from utils.version_tracker import compare_watchlists


def update_token_state(new_watchlist: dict) -> dict:
    """
    بررسی تفاوت با واچ‌لیست قبلی و به‌روزرسانی state کلی سیستم
    """
    state = load_state()
    prev_watchlist = state.get("latest_watchlist", {}).get("data")

    # مقایسه با نسخه قبلی (اگر وجود داشته باشد)
    changes = {}
    if prev_watchlist:
        changes = compare_watchlists(prev_watchlist, new_watchlist)
        if not changes["is_new_version"]:
            print("⚠️ واچ‌لیست جدید تفاوت معناداری با قبلی ندارد.")
            return {"updated": False, "reason": "no_change"}

    # ساخت وضعیت جدید واچ‌لیست
    new_watchlist_state = {
        "date": new_watchlist.get("date"),
        "received_at": datetime.utcnow().isoformat(),
        "status": "received",
        "token_count": len(new_watchlist.get("tokens", [])),
        "data": new_watchlist
    }

    # بروزرسانی در state
    state["latest_watchlist"] = new_watchlist_state
    state.setdefault("expected_watchlist_window", {})["status"] = "received"

    save_state(state)
    print(f"✅ state به‌روزرسانی شد برای واچ‌لیست تاریخ {new_watchlist.get('date')}")

    return {
        "updated": True,
        "changes": changes,
        "token_count": new_watchlist_state["token_count"]
    }


# 🧪 تست دستی
if __name__ == "__main__":
    import glob

    files = sorted(glob.glob("data/watchlists/*.json"))
    if len(files) < 2:
        print("❌ حداقل دو فایل واچ‌لیست برای تست نیاز است.")
    else:
        with open(files[-1], encoding="utf-8") as f:
            latest = json.load(f)
        result = update_token_state(latest)
        print("📊 نتیجه:", json.dumps(result, ensure_ascii=False, indent=2))
