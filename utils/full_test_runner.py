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

LOG_FILE = "logs/test_results.jsonl"

def log_result(result: dict):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")

def run_test_on_file(filepath):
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
        return

    msg_type = classify_message_type(content)
    summary = extract_summary(content)

    result["type"] = msg_type
    result["summary"] = summary

    print(f"✅ نوع پیام: {msg_type}")
    print(f"📝 خلاصه:\n{summary if summary else '⛔️ خلاصه‌ای یافت نشد'}")

    log_result(result)

def run_all_tests():
    base_path = "utils/test_inputs"
    print("🚀 شروع تست کامل سیستم با ثبت در فایل لاگ")
    for filename in sorted(os.listdir(base_path)):
        if filename.endswith(".txt"):
            run_test_on_file(os.path.join(base_path, filename))

if __name__ == "__main__":
    run_all_tests()
