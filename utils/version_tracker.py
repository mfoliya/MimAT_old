"""
🔄 بررسی نسخه واچ‌لیست + تحلیل تفاوت‌ها
"""

import os
import json

WATCHLIST_DIR = "data/watchlists"

# ✅ تابع 1: بررسی تکراری بودن نسخه
def is_new_watchlist_version(new_watchlist: list) -> bool:
    """
    بررسی می‌کند که آیا واچ‌لیست جدید، نسخه‌ی تازه‌ای است یا تکراری.

    ورودی:
        new_watchlist: لیست دیکشنری‌های توکن‌ها (ساختار ساده)

    خروجی:
        True → جدید است
        False → تکراری است
    """
    last_file = get_latest_watchlist_path()
    if not last_file:
        return True  # اولین نسخه است

    with open(last_file, "r", encoding="utf-8") as f:
        old_data = json.load(f)
        old_watchlist = old_data.get("tokens", [])

    def simplify(items):
        return sorted([
            {
                "token": (i.get("token") or "").upper(),
                "risk_level": (i.get("risk_level") or "").lower(),
                "tags": sorted(i.get("tags", [])) if isinstance(i.get("tags"), list) else []
            }
            for i in items if i.get("token")
        ], key=lambda x: x["token"])

    return simplify(new_watchlist) != simplify(old_watchlist)


# ✅ تابع 2: تحلیل تفاوت نسخه‌ها
def compare_watchlists(old_data: dict, new_data: dict) -> dict:
    """
    مقایسه دقیق دو نسخه واچ‌لیست (پس از ذخیره)

    خروجی:
        dict شامل:
            - is_new_version: bool
            - added, removed, changed: list[str]
            - old_count, new_count: int
    """
    old_tokens = {item.get('token', '').upper(): item for item in old_data.get("tokens", [])}
    new_tokens = {item.get('token', '').upper(): item for item in new_data.get("tokens", [])}

    added = []
    removed = []
    changed = []

    for name in new_tokens:
        if name not in old_tokens:
            added.append(name)
        elif old_tokens[name] != new_tokens[name]:
            changed.append(name)

    for name in old_tokens:
        if name not in new_tokens:
            removed.append(name)

    is_new_version = bool(added or removed or changed)

    return {
        "is_new_version": is_new_version,
        "added": added,
        "removed": removed,
        "changed": changed,
        "old_count": len(old_tokens),
        "new_count": len(new_tokens)
    }


# 📁 تابع کمکی: گرفتن آخرین فایل
def get_latest_watchlist_path() -> str:
    if not os.path.isdir(WATCHLIST_DIR):
        return None

    files = sorted([
        f for f in os.listdir(WATCHLIST_DIR)
        if f.endswith(".json")
    ], reverse=True)

    if not files:
        return None

    return os.path.join(WATCHLIST_DIR, files[0])


# ✅ تابع ۳: تبدیل لیست توکن‌ها به دیکشنری قابل مقایسه
def extract_token_map(watchlist_data: dict) -> dict:
    """
    ورودی: واچ‌لیست ساختاریافته شامل "tokens"
    خروجی: دیکشنری با کلید نام توکن و مقدار شامل risk_level و tags (برای مقایسه دقیق)

    {
        "TROLL": {"status": "medium", "flags": ["✅20%"]},
        "WATER": {"status": "low", "flags": ["✅20%", "❗️"]},
        ...
    }
    """
    token_map = {}
    for token in watchlist_data.get("tokens", []):
        name = token.get("token", "").upper()
        if not name:
            continue

        raw_risk = token.get("risk_level")
        status = raw_risk.lower() if isinstance(raw_risk, str) else "unknown"
        flags = sorted(token.get("tags", [])) if isinstance(token.get("tags"), list) else []

        token_map[name] = {
            "status": status,
            "flags": flags
        }

    return token_map


# 🧪 تست دستی
if __name__ == "__main__":
    old_file = get_latest_watchlist_path()
    test_file = "data/watchlists/test.json"

    with open(old_file, "r", encoding="utf-8") as f1, open(test_file, "r", encoding="utf-8") as f2:
        old_data = json.load(f1)
        new_data = json.load(f2)

    diffs = compare_watchlists(old_data, new_data)
    print(json.dumps(diffs, ensure_ascii=False, indent=2))
