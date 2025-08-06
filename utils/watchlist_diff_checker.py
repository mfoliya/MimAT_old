# utils/watchlist_diff_checker.py
"""
📦 ماژول: watchlist_diff_checker.py
📌 شرح: بررسی تفاوت‌های دقیق بین دو واچ‌لیست و تولید گزارش تفکیکی
✅ وظایف:
    - مقایسه واچ‌لیست جدید و قدیم
    - استخراج توکن‌های اضافه‌شده، حذف‌شده و تغییر‌یافته
    - تولید خروجی قابل‌تحلیل برای لاگ‌گیری یا واکنش هوشمند
🧩 وابسته به: version_tracker.py (تابع extract_token_map)
"""

import json
import glob
from typing import Dict, List
from utils.version_tracker import extract_token_map


def generate_watchlist_diff(old_watchlist: Dict, new_watchlist: Dict) -> Dict[str, List[str]]:
    """
    مقایسه دقیق بین دو واچ‌لیست ساختاریافته.

    پارامترها:
        old_watchlist (dict): واچ‌لیست قبلی
        new_watchlist (dict): واچ‌لیست جدید

    خروجی:
        dict: {
            "added": [token_name, ...],
            "removed": [token_name, ...],
            "status_changed": [token_name, ...],
            "flags_changed": [token_name, ...],
            "both_changed": [token_name, ...],
            "unchanged": [token_name, ...]
        }
    """
    old_map = extract_token_map(old_watchlist)
    new_map = extract_token_map(new_watchlist)

    added = []
    removed = []
    status_changed = []
    flags_changed = []
    both_changed = []
    unchanged = []

    for name, new_token in new_map.items():
        if name not in old_map:
            added.append(name)
        else:
            old_token = old_map[name]

            # ✅ جلوگیری از خطای مقایسه None
            status_old = old_token.get("status") or ""
            status_new = new_token.get("status") or ""

            flags_old = old_token.get("flags") or []
            flags_new = new_token.get("flags") or []

            status_diff = status_old != status_new
            flags_diff = flags_old != flags_new

            if status_diff and flags_diff:
                both_changed.append(name)
            elif status_diff:
                status_changed.append(name)
            elif flags_diff:
                flags_changed.append(name)
            else:
                unchanged.append(name)

    for name in old_map:
        if name not in new_map:
            removed.append(name)

    return {
        "added": added,
        "removed": removed,
        "status_changed": status_changed,
        "flags_changed": flags_changed,
        "both_changed": both_changed,
        "unchanged": unchanged
    }


# 🧪 تست سریع دستی با دو فایل آخر پوشه watchlists/
if __name__ == "__main__":
    files = sorted(glob.glob("data/watchlists/*.json"))
    if len(files) < 2:
        print("❌ برای تست نیاز به حداقل دو فایل واچ‌لیست است.")
    else:
        with open(files[-2], encoding="utf-8") as f1, open(files[-1], encoding="utf-8") as f2:
            w1 = json.load(f1)
            w2 = json.load(f2)

        diff = generate_watchlist_diff(w1, w2)
        print("📊 تغییرات واچ‌لیست:")
        print(json.dumps(diff, ensure_ascii=False, indent=2))
