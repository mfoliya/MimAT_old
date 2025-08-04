# utils/extract_watchlist_structured.py
# 📦 تبدیل پیام واچ‌لیست به ساختار JSON قابل‌استفاده برای تحلیل

import re

def extract_watchlist_items(text: str):
    """
    ورودی: متن پیام واچ‌لیست (str)
    خروجی: لیست دیکشنری‌های ساختاریافته (list of dict)
    
    نمونه خروجی:
    [
      {"symbol": "TROLL", "status": "green", "warning": True, "gain_percent": None},
      {"symbol": "IMAGINE", "status": "red", "warning": False, "gain_percent": 150},
      ...
    ]
    """
    result = []
    lines = text.strip().splitlines()

    for line in lines:
        if "#" not in line:
            continue

        # تشخیص وضعیت رنگی
        color = "unknown"
        if "🟢" in line:
            color = "green"
        elif "🟡" in line:
            color = "yellow"
        elif "🔴" in line:
            color = "red"

        # استخراج نماد
        symbol_match = re.search(r"#([A-Za-z0-9_]+)", line)
        if not symbol_match:
            continue
        symbol = symbol_match.group(1).upper()

        # تشخیص هشدار ❗️
        warning = "❗️" in line

        # تشخیص درصد سود ✅
        gain_match = re.search(r"✅(\d+)%", line)
        gain_percent = int(gain_match.group(1)) if gain_match else None

        # افزودن به خروجی
        result.append({
            "symbol": symbol,
            "status": color,
            "warning": warning,
            "gain_percent": gain_percent
        })

    return result
