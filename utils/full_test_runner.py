# utils/full_test_runner.py

import os
import sys
import json
from datetime import datetime

# اجازه import از پوشه اصلی پروژه
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.message_classifier import classify_message_type
from utils.extract_summary import extract_summary
from utils.irrelevant_filter import is_irrelevant_message

# مسیر لاگ نهایی تست
LOG_FILE = "logs/test_results.jsonl"

def log_result(result: dict):
    """ثبت نتیجه در فایل JSONL"""
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")

def run_test_on_file(filepath):
    """اجرای تست بر روی یک فایل متنی"""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read().strip()

    filename = os.path.basename(filepath)
    print(f"\n🧪 Running test for: {filename}")

    result = {
        "file": filename,
        "timestamp": datetime.utcnow().isoformat(),
        "type": None,
        "summary": None,
        "skipped": False
    }

    if is_irrelevant_message(content):
        print("⏭ پیام بی‌ربط → نادیده گرفته می‌شود.")
        result["skipped"] = True
        result["type"] = "irrelevant"
        log_result(result)
        return result

    # تحلیل پیام
    msg_type = classify_message_type(content)
    summary = extract_summary(content)

    result["type"] = msg_type
    result["summary"] = summary

    print(f"✅ نوع پیام: {msg_type}")
    print(f"📝 خلاصه:\n{summary if summary else '⛔️ خلاصه‌ای یافت نشد'}")

    log_result(result)
    return result

def run_all_tests():
    """اجرای تست بر روی تمام فایل‌های .txt موجود در پوشه test_inputs"""
    base_path = "utils/test_inputs"
    print("🚀 شروع تست کامل سیستم با ثبت در فایل لاگ")
    
    if not os.path.exists(base_path):
        print(f"❌ پوشه ورودی یافت نشد: {base_path}")
        return

    total, skipped = 0, 0
    for filename in sorted(os.listdir(base_path)):
        if filename.endswith(".txt"):
            total += 1
            result = run_test_on_file(os.path.join(base_path, filename))
            if result and result.get("skipped"):
                skipped += 1

    # آمار نهایی
    print("\n📊 خلاصه تست:")
    print(f"🔢 تعداد کل پیام‌ها: {total}")
    print(f"⏭ پیام‌های بی‌ربط: {skipped}")
    print(f"✅ پردازش‌شده: {total - skipped}")
    print(f"📁 خروجی: {LOG_FILE}")

if __name__ == "__main__":
    run_all_tests()
# اجرای تست کامل سیستم
# با ثبت نتایج در فایل لاگ JSONL
# برای استفاده، این فایل را اجرا کنید و مطمئن شوید که پوشه test_inputs حاوی فایل‌های متنی است.