# test/test_detect_watchlist.py

from utils.detect_watchlist_message import is_watchlist_message

sample_text = """
🔍 واچ‌لیست امروز (چهارشنبه 15 مرداد)

🟢 #House ✅50%
🟡 #SPARK ✅100%
🔴 #poop ❗️
"""

result = is_watchlist_message(sample_text)
print("✅ نتیجه تشخیص:", result)
