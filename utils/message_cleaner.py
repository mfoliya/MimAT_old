import re

def clean_message_text(text: str) -> str:
    """
    پاک‌سازی ساده پیام برای حذف نویزهای رایج (ایموجی، فاصله اضافی، کاراکترهای خاص)
    """
    if not text or not isinstance(text, str):
        return ""

    # حذف ایموجی‌ها
    text = re.sub(r'[^\w\s#/:.\-,\n]', '', text)

    # تبدیل کاراکترهای غیرقابل نمایش به فضای ساده
    text = text.replace("\u200c", " ")  # نیم‌فاصله فارسی
    text = text.replace("\xa0", " ")    # فاصله غیراستاندارد
    text = text.replace("\r", "")       # حذف کرج برگشت

    # پاکسازی فاصله‌های چندتایی
    text = re.sub(r"[ \t]+", " ", text)

    # پاکسازی خطوط خالی پشت‌سرهم
    text = re.sub(r"\n{2,}", "\n", text)

    return text.strip()
