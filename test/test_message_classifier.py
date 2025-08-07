"""
🧪 تست: test_message_classifier.py
📌 وظیفه: تست ماژول message_classifier.py برای طبقه‌بندی پیام‌ها
"""

from utils.message_classifier import classify_message

# تست 1: پیام واچ‌لیست
text1 = "🔍 واچ‌لیست امروز (چهارشنبه 15 مرداد)"
expected1 = "watchlist"
assert classify_message(text1) == expected1
print(f"✅ تست 1: {expected1} ← OK")

# تست 2: پیام تحلیل توکن
text2 = "#تحلیل #LIZARD\nسطح ریسک: کم 📊 📈"
expected2 = "token_analysis"
assert classify_message(text2) == expected2
print(f"✅ تست 2: {expected2} ← OK")

# تست 3: سیگنال پامپ
text3 = "🔴 سطح ریسک: زیاد\nنماد: #BOSS\n📄 آدرس کانترکت:\n📊 معامله در GMGN"
expected3 = "pump_signal"
assert classify_message(text3) == expected3
print(f"✅ تست 3: {expected3} ← OK")

# تست 4: گزارش پامپ
text4 = "#BOSS\nقیمت اولیه: 0.00169\nقیمت الان: 0.00221\n🔥 پامپ: %20 + \n⏰ مدت: 5h 1m 3s"
expected4 = "pump_report"
assert classify_message(text4) == expected4
print(f"✅ تست 4: {expected4} ← OK")

# تست 5: گزارش واچ‌لیست (نیاز به reply_to_pinned=True)
text5 = "🎯 فرصت‌های سودده واچ‌لیست\n#LIZARD 100%\nTOTAL: 720%"
expected5 = "watchlist_report"
assert classify_message(text5, reply_to_pinned=True) == expected5
print(f"✅ تست 5: {expected5} ← OK")

# تست 6: پیام متفرقه
text6 = "سلام بچه‌ها، فردا چه توکنی خوبه؟"
expected6 = "unknown"
assert classify_message(text6) == expected6
print(f"✅ تست 6: {expected6} ← OK")
