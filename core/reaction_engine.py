# core/reaction_engine.py
# واکنش هوشمند به پیام‌ها + ذخیره پیام خام + تحلیل + لاگ + فوروارد

import re
import os
import json
import logging
import traceback
from datetime import datetime
from telethon import TelegramClient
from telethon.tl.functions.messages import ForwardMessagesRequest
from telethon.tl.types import PeerChannel

from utils.message_classifier import classify_message_type
from utils.extract_summary import extract_summary
from utils.irrelevant_filter import is_irrelevant_message
from utils.analysis_store import save_token_analysis
from utils.extract_watchlist_structured import extract_watchlist_items
from utils.watchlist_writer import save_watchlist
from utils.version_tracker import is_new_watchlist_version
from utils.token_state_updater import update_token_state
from utils.duplicate_detector import is_duplicate
from utils.watchlist_diff_checker import generate_watchlist_diff
from core.phase1_logger import log_message
from core.log_register import register_log
from bots.message_sender_bot import send_message

logger = logging.getLogger(__name__)

# بارگذاری تنظیمات
with open("config/config.json") as f:
    config = json.load(f)

api_id = config["api_id"]
api_hash = config["api_hash"]
session_name = config["session_name"]
channel_id = config["channel_id"]
chat_id = config["chat_id"]

# ذخیره پیام خام در raw_messages/
def save_raw_message(message_obj, event_type="new"):
    RAW_DIR = "data/raw_messages"
    os.makedirs(RAW_DIR, exist_ok=True)

    msg_id = getattr(message_obj, "id", None)
    if not msg_id:
        print("❌ پیام فاقد message_id است.")
        return

    file_path = os.path.join(RAW_DIR, f"msg_{msg_id}.json")
    data = {
        "id": msg_id,
        "date": str(message_obj.date),  # ✅ تبدیل تاریخ به رشته
        "event_type": event_type,
        "text": message_obj.message,
        "raw_data": json.loads(json.dumps(message_obj.to_dict(), default=str))  # ✅ جلوگیری از datetime error
    }

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"📩 پیام ذخیره شد: {file_path}")


# فوروارد پیام به گروه تستی
async def forward_original_message(msg_id):
    try:
        async with TelegramClient(session_name, api_id, api_hash) as client:
            result = await client(ForwardMessagesRequest(
                from_peer=PeerChannel(channel_id),
                id=[msg_id],
                to_peer=PeerChannel(chat_id)
            ))
            forwarded_id = result.updates[0].message.id
            print(f"📤 پیام فوروارد شد: msg_id={msg_id} → forwarded_id={forwarded_id}")
            return forwarded_id
    except Exception as e:
        print(f"❌ فوروارد ناموفق: {e}")
        return None

# استخراج کانترکت و نماد
def extract_contract_address(text):
    match = re.search(r'(?:آدرس کانترکت|کانترکت):\s*`?([A-Za-z0-9]{25,})`?', text)
    return match.group(1) if match else None

def extract_token_name(text):
    match = re.search(r"#([A-Za-z0-9_]{2,20})", text)
    return match.group(1).upper() if match else None

# 🧩 واکنش کامل به پیام واچ‌لیست
def handle_watchlist_message(message, event_type="new"):
    msg_id = message.id
    text = message.message

    # 1. ذخیره پیام خام
    save_raw_message(message, event_type)

    # 2. استخراج ساختار
    watchlist_data = extract_watchlist_items(text, msg_id)
    structured_tokens = watchlist_data["tokens"]
    date = watchlist_data["date"]

    if not structured_tokens:
        print("⚠️ واچ‌لیست ساختاریافته خالی است.")
        return

    # 3. بررسی تکراری نبودن
    if not is_new_watchlist_version(structured_tokens):
        print("⚠️ نسخه تکراری است → ذخیره نمی‌شود.")
        return

    # 4. ذخیره در watchlists/
    save_watchlist(watchlist_data, message_id=msg_id)

    # 5. بررسی تفاوت با نسخه قبلی
    from glob import glob
    files = sorted(glob("data/watchlists/*.json"))
    diff = {}
    if len(files) >= 2:
        import json
        with open(files[-2], encoding="utf-8") as f1, open(files[-1], encoding="utf-8") as f2:
            old_data = json.load(f1)
            new_data = json.load(f2)
        diff = generate_watchlist_diff(old_data, new_data)

    # 6. بروزرسانی وضعیت
    update_token_state(watchlist_data)

    # 7. ثبت در لاگ
    register_log(
        message_id=msg_id,
        event_type="watchlist_saved",
        classification="watchlist",
        summary=f"{len(structured_tokens)} tokens | {date}"
    )

# 🧠 واکنش کلی به پیام‌ها
async def handle_message(message, pinned_msg_id=None, event_type="new"):
    try:
        text = message.message or ""
        msg_id = message.id

        if is_irrelevant_message(text):
            logger.info(f"⏭ پیام بی‌ربط نادیده گرفته شد: {msg_id}")
            return

        msg_type = classify_message_type(text)

        if msg_type in ["token_analysis", "signal"] and is_duplicate(msg_id):
            print(f"⚠️ پیام {msg_id} تکراری است → ارسال نمی‌شود.")
            return

        summary = extract_summary(text)
        contract = extract_contract_address(text)
        token_name = extract_token_name(text)
        gmgn_url = f"https://gmgn.ai/sol/token/rGXSM6Ug_{contract}" if contract else None

        if msg_type == "token_analysis" and token_name:
            save_token_analysis(token_name, text, msg_id=msg_id, event_type=event_type)

        if msg_type == "watchlist":
            handle_watchlist_message(message, event_type)
            return

        elif msg_type in ["token_analysis", "signal"]:
            forwarded_id = await forward_original_message(msg_id)

            lines = [
                f"📨 پیام {event_type} دریافت شد",
                f"🆔 ID: {msg_id}",
                f"🔎 نوع: {msg_type}",
                "",
                f"✏️ خلاصه:\n{summary}" if summary else "✏️ خلاصه‌ای موجود نیست"
            ]
            if contract:
                lines.append(f"\n📌 [معامله در GMGN (کلیک و مشاهده)]({gmgn_url})")

            full_msg = "\n".join(lines)

            if forwarded_id:
                await send_message(full_msg, reply_to_id=forwarded_id)
            else:
                await send_message(full_msg)

        # 📝 ثبت در لاگ ساختاریافته روزانه
        log_entry = {
            "msg_id": msg_id,
            "msg_type": msg_type,
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),  # ✅ تبدیل شده برای JSON
            "token_name": token_name,
            "summary": summary,
            "has_contract": bool(contract),
            "gmgn_link": gmgn_url
        }
        log_message(log_entry)

    except Exception as e:
            logger.error(f"❌ خطا در reaction_engine:\n{traceback.format_exc()}")