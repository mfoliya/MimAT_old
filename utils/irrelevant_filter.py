# utils/irrelevant_filter.py
# نادیده‌گیری پیام‌های بی‌ربط یا تبلیغاتی

import re

def is_irrelevant_message(text: str) -> bool:
    text = text.lower()

    # پیام‌های کوتاه و بی‌معنا
    if len(text.strip()) < 20:
        return True

    # فقط ایموجی یا نمادهای تکراری
    if re.fullmatch(r"[^\w\s]{5,}", text.strip()):
        return True

    # تبلیغ، ادمین، دوره، گروه و ... 
    ad_keywords = [
        "joinchat", "t.me/", "برای ارتباط", "ادمین", "دوره آموزشی",
        "تبلیغ", "کانال ما", "ربات خرید", "سیگنال رایگان", "خرید اشتراک",
        "لینک گروه", "مربی", "سپاس", "پرداخت"
    ]
    if any(kw in text for kw in ad_keywords):
        return True

    # اگر هیچ واژه کلیدی مهمی نداشته باشه → بی‌ربط
    core_keywords = ["واچ‌لیست", "تحلیل", "سیگنال", "آدرس کانترکت", "gmgn", "📈", "#"]
    if not any(kw in text for kw in core_keywords):
        return True

    return False

# 🧪 تست سریع
if __name__ == "__main__":
    test = "برای ارتباط با ادمین به لینک زیر مراجعه کنید"
    print("بی‌ربط؟", is_irrelevant_message(test))
