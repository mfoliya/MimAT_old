# utils/detect_watchlist_message.py

import re
from datetime import datetime

def normalize_text(text):
    replacements = {
        '“': '"', '”': '"',
        '‘': "'", '’': "'",
        '«': '"', '»': '"',
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

def is_watchlist_message(text: str, msg_time: datetime = None) -> bool:
    text = normalize_text(text)
    joined_text = " ".join(text.strip().splitlines()).lower()

    # معیار ۱: وجود واژه واچ‌لیست + تاریخ شمسی
    if re.search(r"واچ[‌]؟لیست\s+امروز\s*\(.+\d+\s+(فروردین|اردیبهشت|خرداد|تیر|مرداد|شهریور|مهر|آبان|آذر|دی|بهمن|اسفند)\)", joined_text):
        return True

    # معیار ۲: وجود خطوط نماد با ایموجی رنگی
    token_lines = re.findall(r"^[🟢🟡🔴]\s+#?[A-Za-z0-9_]+.*$", text, re.MULTILINE)
    if len(token_lines) >= 5:
        return True

    # معیار ۳: وجود عبارت WinRate یا درصدها
    if "winrate" in joined_text or re.search(r"✅\d+%", joined_text):
        return True

    # معیار ۴: زمان ارسال (بین 22:00 تا 00:30)
    if msg_time:
        if msg_time.hour in [22, 23] or (msg_time.hour == 0 and msg_time.minute <= 30):
            return True

    return False
