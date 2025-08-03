# test/test_message_classifier.py

"""
🧪 تست طبقه‌بندی پیام‌ها با استفاده از message_classifier.py
"""

from utils.message_classifier import classify_message_type


def test_message_classification():
    samples = [
        ("🔍 واچ‌لیست امروز (۲ مرداد)", "watchlist"),
        ("📈 سطح ریسک: متوسط\n📊 حجم: 300K\n#ZORO", "token_analysis"),
        ("آدرس کانترکت: ABC123... \nلینک خرید در GMGN", "signal"),
        ("قیمت اولیه: 0.001\nقیمت الان: 0.01", "pump_report"),
        ("فرصت‌های سودده ۲۴ ساعت اخیر", "watchlist_report"),
        ("👋 سلام خوبی؟", "unknown")
    ]

    for i, (text, expected) in enumerate(samples, 1):
        result = classify_message_type(text)
        status = "✅" if result == expected else "❌"
        print(f"{status} تست {i}: {result} ← باید باشد: {expected}")


if __name__ == "__main__":
    test_message_classification()
