# utils/analysis_store.py
# ذخیره تحلیل هر توکن به‌صورت فایل مجزا در data/token_analysis/

import os
import json
from datetime import datetime

OUTPUT_DIR = "data/token_analysis"

def save_token_analysis(token_name: str, text: str, msg_id: int = None, event_type: str = "new") -> str:
    """
    ذخیره تحلیل متنی برای هر توکن به‌صورت فایل مجزا (JSON)
    """
    if not token_name:
        raise ValueError("❌ نام توکن نامعتبر است")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H-%M-%S")
    filename = f"{token_name.upper()}_{timestamp}.json"
    filepath = os.path.join(OUTPUT_DIR, filename)

    data = {
        "token": token_name.upper(),
        "timestamp": timestamp,
        "event_type": event_type,
        "message_id": msg_id,
        "content": text.strip()
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"📥 تحلیل ذخیره شد: {filepath}")
    return filepath

# 🧪 تست ساده
if __name__ == "__main__":
    test_text = "🟡 سطح ریسک: متوسط\n🏷️ قیمت: 0.0012\n📊 حجم: 200k"
    save_token_analysis("TOK123", test_text, msg_id=12345, event_type="new")
