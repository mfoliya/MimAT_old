"""
🧪 تست: test_message_classifier.py
📌 وظیفه: تست ماژول message_classifier.py
"""

from utils.message_classifier import classify_message

# تست 1: پیام واچ‌لیست (پین‌شده)
text1 = "🔍 واچ‌لیست امروز (چهارشنبه 15 مرداد)"
expected1 = "watchlist"
assert classify_message(text1, is_pinned=True) == expected1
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

# تست 4: گزارش پامپ (ریپلای به سیگنال)
text4 = "#BOSS\nقیمت اولیه: 0.00169\nقیمت الان: 0.00221"
expected4 = "pump_report"
assert classify_message(text4, reply_to_signal=True) == expected4
print(f"✅ تست 4: {expected4} ← OK")

# تست 5: گزارش واچ‌لیست (ریپلای به پین‌شده)
text5 = "🎯 فرصت‌های سودده واچ‌لیست\n#LIZARD 100%\nTOTAL: 720%"
expected5 = "watchlist_report"
assert classify_message(text5, reply_to_pinned=True) == expected5
print(f"✅ تست 5: {expected5} ← OK")

# تست 6: پیام متفرقه
text6 = "سلام بچه‌ها، فردا چه توکنی خوبه؟"
expected6 = "unknown"
assert classify_message(text6) == expected6
print(f"✅ تست 6: {expected6} ← OK")
