# utils/extract_watchlist_structured.py

import re
from datetime import datetime
from persiantools.jdatetime import JalaliDate

def extract_watchlist_structured(text: str) -> dict:
    lines = text.strip().splitlines()
    result = {
        "date": None,
        "network": None,
        "tokens": [],
        "winrate": None
    }

    # تاریخ
    date_match = re.search(r"\((.+\d+\s+(فروردین|اردیبهشت|خرداد|تیر|مرداد|شهریور|مهر|آبان|آذر|دی|بهمن|اسفند))\)", text)
    if date_match:
        jalali_str = date_match.group(1).strip()
        try:
            parts = jalali_str.split()
            if len(parts) >= 2:
                day = int(parts[1])
                month_map = {
                    "فروردین": 1, "اردیبهشت": 2, "خرداد": 3,
                    "تیر": 4, "مرداد": 5, "شهریور": 6,
                    "مهر": 7, "آبان": 8, "آذر": 9,
                    "دی": 10, "بهمن": 11, "اسفند": 12
                }
                month = month_map.get(parts[2], 1)
                today = JalaliDate.today()
                year = today.year
                result["date"] = f"{year:04d}-{month:02d}-{day:02d}"
        except:
            pass

    # شبکه
    for line in lines:
        if "شبکه" in line.lower():
            result["network"] = line.replace("شبکه", "").replace("solana", "Solana").strip()

    # توکن‌ها
    for line in lines:
        match = re.match(r"^[🟢🟡🔴]\s+#?([A-Za-z0-9_]+)\s*\(([^)]+)\)?\s*(.*)", line.strip())
        if match:
            symbol = match.group(1)
            status = line[0]
            status_map = {"🟢": "green", "🟡": "yellow", "🔴": "red"}
            flags = match.group(2).split(" ") + match.group(3).split(" ")
            flags = [f.strip() for f in flags if f.strip()]
            result["tokens"].append({
                "name": symbol,
                "status": status_map.get(status, "unknown"),
                "flags": flags
            })

    # WinRate
    wr = re.search(r"winrate[:：]?\s*(\d+%)", text, re.IGNORECASE)
    if wr:
        result["winrate"] = wr.group(1)

    return result
