# scripts/generate_test_inputs.py

import os

TEST_INPUTS_DIR = "utils/test_inputs"
os.makedirs(TEST_INPUTS_DIR, exist_ok=True)

sample_messages = {
    "watchlist_sample.txt": """
📌 واچ‌لیست امروز (جمعه ۱۲ مرداد)
🟢 #FROG
🟢 #MASK
🟡 #PEPE
🔴 #RUG
""",

    "analysis_sample.txt": """
🔍 تحلیل توکن
نماد: #MASK
آدرس کانترکت: 9abcDEFghijKLMNoPQRSTuvWXYZ1234567
قیمت: 0.0122
ریسک: متوسط
""",

    "signal_sample.txt": """
📨 سیگنال خرید
▫️ نماد: #MASK
🏷️ قیمت: 0.0122
📊 معامله در GMGN
""",

    "irrelevant_sample.txt": """
سلام دوستان، امروز بازار خیلی خوبه.
فردا تولد منه. 🎂
""",

    "pump_sample.txt": """
🚀 پامپ قوی
نماد: #PEPE
قیمت اولیه: 0.001
قیمت فعلی: 0.004
درصد رشد: +300%
"""
}

for filename, content in sample_messages.items():
    path = os.path.join(TEST_INPUTS_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip())

print("✅ فایل‌های تستی در utils/test_inputs ساخته شدند.")
