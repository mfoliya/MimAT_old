# utils/date_converter.py

import re
import jdatetime
from datetime import datetime

# نگاشت ماه‌های فارسی به عدد
PERSIAN_MONTHS = {
    "فروردین": 1,
    "اردیبهشت": 2,
    "خرداد": 3,
    "تیر": 4,
    "مرداد": 5,
    "شهریور": 6,
    "مهر": 7,
    "آبان": 8,
    "آذر": 9,
    "دی": 10,
    "بهمن": 11,
    "اسفند": 12,
}

def convert_persian_date_to_gregorian(persian_text: str, current_year=1404) -> str:
    """
    تبدیل تاریخ شمسی به میلادی
    ورودی: مثل «چهارشنبه 15 مرداد»
    خروجی: '2025-08-06'
    """
    match = re.search(r"(\d{1,2})\s+([آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی]+)", persian_text)
    if not match:
        return "UNKNOWN"

    day = int(match.group(1))
    month_name = match.group(2)
    month = PERSIAN_MONTHS.get(month_name)

    if not month:
        return "UNKNOWN"

    try:
        jalali_date = jdatetime.date(current_year, month, day)
        gregorian_date = jalali_date.togregorian()
        return gregorian_date.strftime("%Y-%m-%d")
    except:
        return "UNKNOWN"
