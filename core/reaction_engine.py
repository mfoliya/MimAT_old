# core/reaction_engine.py
# واکنش هوشمند به پیام‌ها + فوروارد + fallback + لاگ دقیق

import re
import json
import logging
from datetime import datetime
from utils.message_classifier import classify_message_type
from utils.extract_summary import extract_summary
from utils.irrelevant_filter import is_irrelevant_message
from utils.analysis_store import save_token_analysis
from utils.extract_watchlist_structured import extract_watchlist_structured
from utils.watchlist_writer import save_watchlist
from utils.token_state_updater import update_token_state
from utils.duplicate_detector import is_duplicate
from core.phase1_logger import log_message
from bots.message_sender_bot import send_message

from telethon import TelegramClient
from telethon.tl.functions.messages import ForwardMessagesRequest
from telethon.tl.types import PeerChannel

logger = logging.getLogger(__name__)

# بارگذاری config
with open("config/config.json") as f:
    config = json.load(f)

api_id = config["api_id"]
api_hash = config["api_hash"]
session_name = config["session_name"]
channel_id = config["channel_id"]
chat_id = config["chat_id"]

# تلاش برای فوروارد پیام اصلی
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
def extract_contract_address(text):
    match = re.search(r'(?:آدرس کانترکت|کانترکت):\s*`?([A-Za-z0-9]{25,})`?', text)
    return match.group(1) if match else None

def extract_token_name(text):
    match = re.search(r"#([A-Za-z0-9_]{2,20})", text)
    return match.group(1).upper() if match else None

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
            structured = extract_watchlist_structured(text)
            save_watchlist(structured)
            update_token_state(structured)
            await send_message(text.strip(), pin=True)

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
                print("⚠️ فوروارد نشد → ارسال پیام بدون ریپلای")
                await send_message(full_msg)

        log_entry = {
            "msg_id": msg_id,
            "msg_type": msg_type,
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "token_name": token_name,
            "summary": summary,
            "has_contract": bool(contract),
            "gmgn_link": gmgn_url
        }
        log_message(log_entry)

    except Exception as e:
        logger.error(f"❌ خطا در reaction_engine: {e}")
