# utils/version_tracker.py

"""
🔄 مقایسه نسخه‌های واچ‌لیست
✅ وظایف:
    - بررسی تفاوت توکن‌ها، تاریخ و وضعیت‌ها
    - تشخیص نسخه جدید یا تکراری بودن
    - بازگرداندن خلاصه‌ای از تفاوت‌ها
"""

def compare_watchlists(old_data: dict, new_data: dict) -> dict:
    old_tokens = {item['name']: item for item in old_data.get("tokens", [])}
    new_tokens = {item['name']: item for item in new_data.get("tokens", [])}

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


# 🧪 تست سریع
if __name__ == "__main__":
    import json

    with open("data/watchlists/latest.json", "r", encoding="utf-8") as f1, open("data/watchlists/test.json", "r", encoding="utf-8") as f2:
        old_data = json.load(f1)
        new_data = json.load(f2)

    diffs = compare_watchlists(old_data, new_data)
    print(json.dumps(diffs, ensure_ascii=False, indent=2))
