# test/test_channel_listener.py

"""
🧪 تست عملکرد channel_listener.py با استفاده از پیام ساختگی
"""

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.message_classifier import classify_message_type


# ⚙️ شبیه‌سازی یک پیام دریافتی از تلگرام
class FakeMessage:
    def __init__(self, text, sender_id=123, is_reply=False):
        self.text = text
        self.sender_id = sender_id
        self.is_reply = is_reply

    def __str__(self):
        return f"[پیام ساختگی] {self.text}"


def handle_fake_message(msg: FakeMessage):
    print(f"\n📥 دریافت پیام: {msg}")
    msg_type = classify_message_type(msg.text)
    print(f"🔍 نوع پیام تشخیص داده‌شده: {msg_type}")
    return msg_type


# 🧪 اجرای تست‌ها
def run_channel_listener_tests():
    samples = [
        "🔍 واچ‌لیست امروز: فرصت‌های خوب پیش رو",
        "📈 سطح ریسک: پایین\n📊 حجم: 200K\n#BOSS",
        "آدرس کانترکت: 0xabc123\nلینک خرید: gmgn.ai",
        "قیمت اولیه: 0.001\nقیمت الان: 0.01",
        "فرصت‌های سودده ۲۴ ساعت اخیر",
        "❤️ سلام بچه‌ها خوبی؟"
    ]

    for i, text in enumerate(samples, 1):
        fake_msg = FakeMessage(text)
        result = handle_fake_message(fake_msg)
        status = "✅" if result != "unknown" or i == 6 else "❌"
        print(f"{status} تست {i}")


if __name__ == "__main__":
    run_channel_listener_tests()
