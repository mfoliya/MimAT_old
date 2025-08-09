"""
📦 ماژول: message_classifier.py
📌 وظیفه: تشخیص نوع پیام دریافتی از کانال میم‌کوین‌یاب
📥 ورودی: متن پیام + کانتکست (پین بودن، ریپلای به چه نوعی)
📤 خروجی: یکی از موارد زیر:
    - watchlist
    - token_analysis
    - pump_signal
    - pump_report
    - watchlist_report
    - unknown
"""

import re
from typing import Pattern

# الگوها
RE_TOKEN_HASHTAG: Pattern = re.compile(r"#\w{2,20}")
RE_PERCENT_TAG: Pattern = re.compile(r"#\w+\s+\d+%")
RE_CONTRACT_LINE: Pattern = re.compile(
    r"(?:contract\s*address|آدرس\s*کانترکت)\s*[:：]\s*([^\s\n]+)", re.I
)
RE_GMGN_LINK: Pattern = re.compile(
    r"(?:gmgn\.ai|t\.me/(?:GMGN|gmgnaibot|GMGN_[a-z0-9_]+))", re.I
)

def is_watchlist_performance_report(text: str, reply_to_pinned: bool = False) -> bool:
    """تشخیص گزارش عملکرد واچ‌لیست"""
    return (
        "فرصت‌های سودده" in text
        or "۲۴ ساعت اخیر" in text
        or "24 ساعت اخیر" in text
        or "TOTAL:" in text or "Total:" in text
        or bool(RE_PERCENT_TAG.search(text))
        or reply_to_pinned
    )

def is_pump_signal(text: str) -> bool:
    """تشخیص سیگنال پامپ"""
    tl = text.lower()
    has_contract = bool(RE_CONTRACT_LINE.search(text))
    has_gmgn = bool(RE_GMGN_LINK.search(text) or "gmgn" in tl)
    has_symbol = ("نماد" in text) or bool(RE_TOKEN_HASHTAG.search(text))
    has_risk = ("سطح ریسک" in text) or ("risk" in tl)

    if has_contract and has_gmgn:
        return True
    if has_symbol and (has_contract or has_gmgn or "📊 معامله در gmgn" in tl or has_risk):
        return True
    return False

def classify_message(
    text: str,
    *,
    is_pinned: bool = False,
    reply_to_pinned: bool = False,
    reply_to_signal: bool = False
) -> str:
    tl = text.lower()

    # ۱) واچ‌لیست (فقط پین‌شده)
    if is_pinned and ("واچ‌لیست امروز" in text or "🔍 واچ‌لیست" in text):
        return "watchlist"

    # ۲) گزارش واچ‌لیست
    if is_watchlist_performance_report(text, reply_to_pinned=reply_to_pinned):
        return "watchlist_report"

    # ۳) تحلیل توکن
    if "#تحلیل" in text and RE_TOKEN_HASHTAG.search(text):
        return "token_analysis"

    # ۴) سیگنال پامپ
    if is_pump_signal(text):
        return "pump_signal"

    # ۵) گزارش پامپ
    has_now = ("قیمت الان" in text) or ("قیمت فعلی" in text)
    has_init = ("قیمت اولیه" in text)
    if (has_now and reply_to_signal) or (has_now and has_init):
        return "pump_report"

    return "unknown"

# سازگاری با امضای قدیمی
def classify_message_type(text: str) -> str:
    return classify_message(text, is_pinned=False, reply_to_pinned=False, reply_to_signal=False)
