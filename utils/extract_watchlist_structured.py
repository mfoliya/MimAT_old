# utils/extract_watchlist_structured.py

import re
from utils.date_converter import convert_persian_date_to_gregorian  # ماژول جداگانه برای تبدیل تاریخ شمسی به میلادی

def extract_watchlist_items(text: str, msg_id: int) -> dict:
    result = []
    lines = text.strip().splitlines()

    # 🔍 تشخیص تاریخ شمسی از خط اول پیام
    date = "UNKNOWN"
    header_match = re.search(r"\((.*?)\)", text)
    if header_match:
        persian_date = header_match.group(1)
        date = convert_persian_date_to_gregorian(persian_date)

    for line in lines:
        if "#" not in line:
            continue

        # ریسک براساس رنگ
        risk = None
        if "🟢" in line:
            risk = "low"
        elif "🟡" in line:
            risk = "medium"
        elif "🔴" in line:
            risk = "high"

        # استخراج نماد
        token_match = re.search(r"#([A-Za-z0-9_]+)", line)
        if not token_match:
            continue
        token = token_match.group(1).upper()

        # استخراج تگ‌ها
        tags = []
        for tag in ["✅", "❗️", "⚠️"]:
            found = re.findall(rf"{re.escape(tag)}\d*%?", line)
            tags.extend(found)

        # استخراج لینک Dexscreener
        link_match = re.search(r"\((https://dexscreener.com[^\s)]+)\)", line)
        link = link_match.group(1) if link_match else None

        result.append({
            "token": token,
            "risk_level": risk,
            "tags": tags,
            "link": link
        })

    return {
        "tokens": result,
        "date": date,
        "source_msg_id": msg_id
    }
