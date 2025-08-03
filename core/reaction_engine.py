# core/reaction_engine.py
# تصمیم‌گیری و واکنش به پیام‌ها براساس نوع، استخراج خلاصه و ارسال به گروه

import re
import logging
from datetime import datetime
from utils.message_classifier import classify_message_type
from utils.extract_summary import extract_summary
from utils.irrelevant_filter import is_irrelevant_message
from utils.analysis_store import save_token_analysis
from core.phase1_logger import log_message
from bots.message_sender_bot import send_message  # نسخه async

logger = logging.getLogger(__name__)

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

        # ⏳ فیلتر پیام‌های بی‌ربط
        if is_irrelevant_message(text):
            logger.info(f"⏭ پیام بی‌ربط نادیده گرفته شد: {msg_id}")
            return

        msg_type = classify_message_type(text)
        summary = extract_summary(text)
        contract = extract_contract_address(text)
        token_name = extract_token_name(text)
        gmgn_url = f"https://gmgn.ai/sol/token/rGXSM6Ug_{contract}" if contract else None

        # 🧠 ذخیره تحلیل اگر پیام از نوع تحلیل توکن بود
        if msg_type == "token_analysis" and token_name:
            save_token_analysis(token_name, text, msg_id=msg_id, event_type=event_type)

        # فقط پیام‌های قابل‌توجه ارسال شوند
        if msg_type in ["watchlist", "token_analysis", "signal"]:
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
            await send_message(full_msg, reply_to_id=pinned_msg_id)

        # ساخت لاگ ساخت‌یافته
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
