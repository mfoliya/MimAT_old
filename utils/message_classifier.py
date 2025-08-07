"""
📦 ماژول: message_classifier.py
📌 وظیفه: تشخیص نوع پیام دریافتی از کانال میم‌کوین‌یاب
📥 ورودی: متن پیام
📤 خروجی: یکی از موارد زیر:
    - watchlist
    - token_analysis
    - pump_signal
    - pump_report
    - watchlist_report
    - unknown
"""

import re

def is_watchlist_performance_report(text: str, reply_to_pinned: bool = False) -> bool:
    """
    تشخیص پیام گزارش عملکرد واچ‌لیست (مثلاً فرصت‌های سودده ۲۴ ساعت اخیر)
    """
    conditions_met = (
        "فرصت‌های سودده" in text or
        "۲۴ ساعت اخیر" in text or
        "24 ساعت اخیر" in text or
        "درصد سود" in text or
        "سودده" in text or
        "total:" in text.lower() or
        re.search(r"#\w+\s+\d+%", text) is not None
    )
    return conditions_met or reply_to_pinned


def classify_message(text: str, reply_to_pinned: bool = False) -> str:
    """
    طبقه‌بندی نوع پیام بر اساس محتوای آن
    """
    text_lower = text.lower()

    if "واچ‌لیست امروز" in text or "🔍 واچ‌لیست" in text:
        return "watchlist"

    if "آدرس کانترکت" in text or "📊 معامله در GMGN" in text:
        return "pump_signal"

    if "قیمت اولیه" in text and "قیمت الان" in text:
        return "pump_report"

    if "سطح ریسک" in text and ("📈" in text or "📊" in text):
        return "token_analysis"

    if is_watchlist_performance_report(text, reply_to_pinned=reply_to_pinned):
        return "watchlist_report"

    return "unknown"


# برای سازگاری با ماژول‌های قدیمی بدون reply context
def classify_message_type(text: str) -> str:
    return classify_message(text, reply_to_pinned=False)
