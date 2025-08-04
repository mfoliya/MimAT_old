# scripts/fetch_last_7nights.py
# واکشی پیام‌های ۷ شب گذشته از ساعت 23:42 تا الان، برای هر شب به صورت مجزا

import os
import json
from datetime import datetime, timedelta, time, timezone
from telethon.sync import TelegramClient
from telethon.tl.functions.messages import GetHistoryRequest, GetMessagesRequest
from telethon.tl.types import InputMessageID

# === تنظیمات پروژه
with open("config/config.json", encoding="utf-8") as f:
    config = json.load(f)

api_id = config["api_id"]
api_hash = config["api_hash"]
session_name = config["session_name"]
channel_id = config["channel_id"]

# === تعداد شب‌های گذشته
TOTAL_NIGHTS = 7

# === پاکسازی برای JSON
def sanitize_for_json(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, (bytes, bytearray)):
        return f"<{type(obj).__name__} removed>"
    elif isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [sanitize_for_json(i) for i in obj]
    elif isinstance(obj, tuple):
        return tuple(sanitize_for_json(i) for i in obj)
    else:
        return obj

# === ذخیره پیام
def save_message(msg_dict, msg_id, save_dir):
    clean_msg = sanitize_for_json(msg_dict)
    path = os.path.join(save_dir, f"msg_{msg_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(clean_msg, f, ensure_ascii=False, indent=2)
    print(f"💾 ذخیره شد: msg_{msg_id}.json")

# === اجرای اصلی برای هر شب
client = TelegramClient(session_name, api_id, api_hash)

with client:
    entity = client.get_entity(channel_id)

    for day_offset in range(1, TOTAL_NIGHTS + 1):
        target_date = datetime.now(timezone.utc).date() - timedelta(days=day_offset)
        start_time = datetime.combine(target_date, time(23, 42), tzinfo=timezone.utc)
        now_utc = datetime.now(timezone.utc)

        print(f"\n📆 شب {target_date} – واکشی از {start_time.isoformat()} تا {now_utc.isoformat()}")

        save_dir = f"data/archive_raw/{start_time.strftime('%Y-%m-%dT%H-%M')}"
        os.makedirs(save_dir, exist_ok=True)

        offset_id = 0
        limit = 100
        all_msgs = []

        while True:
            history = client(GetHistoryRequest(
                peer=entity,
                limit=limit,
                offset_date=None,
                offset_id=offset_id,
                max_id=0,
                min_id=0,
                add_offset=0,
                hash=0
            ))

            if not history.messages:
                break

            for msg in history.messages:
                if msg.date < start_time:
                    break

                msg_dict = msg.to_dict()
                msg_dict["fetched_at"] = now_utc.isoformat()
                msg_dict["event_type"] = f"after_{start_time.strftime('%H-%M')}"

                reply_id = msg.reply_to_msg_id
                if reply_id:
                    try:
                        reply_msg = client(GetMessagesRequest(id=[InputMessageID(reply_id)]))
                        if reply_msg.messages:
                            msg_dict["reply_to_message"] = reply_msg.messages[0].to_dict()
                            print(f"🔁 پیام مرجع دریافت شد: {reply_id}")
                    except Exception as e:
                        print(f"⚠️ خطا در دریافت پیام مرجع {reply_id}: {e}")

                save_message(msg_dict, msg.id, save_dir)
                all_msgs.append(msg_dict)

            offset_id = history.messages[-1].id

            if history.messages[-1].date < start_time:
                break

        print(f"✅ شب {target_date}: مجموع پیام‌های ذخیره‌شده: {len(all_msgs)}")
