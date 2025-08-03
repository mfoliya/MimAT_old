# utils/version_tracker.py

"""
مقایسه نسخه‌های مختلف واچ‌لیست و تشخیص تغییرات مهم
"""

from typing import Dict, List


def extract_token_map(watchlist: Dict) -> Dict[str, Dict]:
    """
    ساخت دیکشنری با کلید: نام توکن
    """
    token_map = {}
    for token in watchlist.get("tokens", []):
        name = token.get("name", "").upper().strip()
        if name:
            token_map[name] = {
                "status": token.get("status", "").lower(),
                "flags": sorted([f.strip() for f in token.get("flags", []) if f.strip()])
            }
    return token_map


def compare_watchlists(old_watchlist: Dict, new_watchlist: Dict) -> Dict:
    """
    مقایسه دو واچ‌لیست ساختاریافته و ارائه تغییرات محتوایی
    """
    old_map = extract_token_map(old_watchlist)
    new_map = extract_token_map(new_watchlist)

    added = []
    removed = []
    changed = []

    for name in new_map:
        if name not in old_map:
            added.append(name)
        else:
            old_token = old_map[name]
            new_token = new_map[name]
            if old_token != new_token:
                changed.append(name)

    for name in old_map:
        if name not in new_map:
            removed.append(name)

    is_new_version = bool(added or removed or changed)

    return {
        "is_new_version": is_new_version,
        "added_tokens": added,
        "removed_tokens": removed,
        "changed_flags": changed
    }


# 🧪 تست دستی مستقل
if __name__ == "__main__":
    import json

    with open("data/watchlists/watchlist_1403-05-10.json", "r", encoding="utf-8") as f1, \
         open("data/watchlists/watchlist_1403-05-11.json", "r", encoding="utf-8") as f2:
        w1 = json.load(f1)
        w2 = json.load(f2)

        diff = compare_watchlists(w1, w2)
        print("📊 نتیجه مقایسه:")
        print(json.dumps(diff, ensure_ascii=False, indent=2))
