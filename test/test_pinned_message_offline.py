# test/test_pinned_message_offline.py
# شبیه‌سازی پردازش پیام پین‌شده بدون اتصال زنده

import json
from utils.message_classifier import classify_message_type
from utils.extract_watchlist_structured import extract_watchlist_items
from utils.watchlist_writer import save_watchlist
from utils.version_tracker import is_new_version
from utils.watchlist_diff_checker import compare_versions
from utils.token_state_updater import update_token_states
from core.phase1_logger import log_message

# مسیر فایل آرشیوشده پیام پین‌شده (مثلاً msg_11400.json)
RAW_MESSAGE_PATH = "data/raw_messages/msg_11400.json"

def run_offline_pinned_test():
    with open(RAW_MESSAGE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    text = data.get("message", "")
    msg_id = data.get("id", 0)

    print(f"\n📌 تست پیام پین‌شده با ID: {msg_id}")

    msg_type = classify_message_type(text)
    print(f"🔍 نوع پیام: {msg_type}")

    if msg_type != "watchlist":
        print("⚠️ پیام پین‌شده واچ‌لیست نیست. تست رد شد.")
        return

    token_items = extract_watchlist_items(text)
    print(f"✅ تعداد آیتم‌ها: {len(token_items)}")

    filepath = save_watchlist(token_items, msg_id=msg_id)

    if not is_new_version(filepath):
        print("🔁 نسخه تکراری است. واچ‌لیست قبلاً ذخیره شده.")
        return

    diffs = compare_versions(filepath)
    print(f"📈 تغییرات نسبت به نسخه قبلی: {diffs}")

    update_token_states(token_items)
    log_message(data, msg_type="watchlist", event_type="pinned")

    print("✅ تست سرد موفقیت‌آمیز بود.")

if __name__ == "__main__":
    run_offline_pinned_test()
