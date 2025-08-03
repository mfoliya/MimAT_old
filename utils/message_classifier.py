# utils/message_classifier.py

import re

def is_watchlist_performance_report(text: str, reply_to_pinned: bool = False) -> bool:
    conditions_met = (
        "فرصت‌های سودده" in text or
        "24 ساعت اخیر" in text or
        "total:" in text.lower() or
        re.search(r"#\w+\s+\d+%", text) is not None
    )
    if conditions_met and reply_to_pinned:
        return True
    return False

def classify_message(text):
    text = text.lower()

    # پیام واچ‌لیست اولیه
    if "واچ‌لیست امروز" in text or "🔍 واچ‌لیست" in text:
        return "watchlist"

    # پیام سیگنال: شامل آدرس کانترکت + لینک خرید
    if "آدرس کانترکت" in text and "gmgn" in text:
        return "signal"

    # پیام گزارش پامپ
    if "قیمت اولیه" in text and "قیمت الان" in text:
        return "pump_report"

    # پیام تحلیل توکن (تحلیل دقیق با سطح ریسک، تغییرات قیمت، حجم، صرافی و ...)
    if "سطح ریسک" in text and "📈" in text and "📊" in text:
        return "token_analysis"

    # پیام گزارش عملکرد واچ‌لیست (پیش از واچ‌لیست روز)
    if is_watchlist_performance_report(text, reply_to_pinned=False):  # در engine مقدار واقعی می‌فرسته
        return "watchlist_report"

    return "unknown"

# ⬇️ برای سازگاری با ایمپورت در فایل‌های دیگر
def classify_message_type(text):
    return classify_message(text)
