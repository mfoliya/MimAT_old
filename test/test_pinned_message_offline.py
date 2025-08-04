# bots/pinned_message_manager.py

"""
📌 مدیریت پیام پین‌شده کانال
- دریافت ID پیام پین‌شده
- بررسی تغییر نسبت به قبل
- واکنش و ذخیره واچ‌لیست جدید در صورت لزوم
"""

import logging
from telethon.tl.functions.channels import GetFullChannelRequest
from telethon.tl.types import PeerChannel
from utils.message_classifier import classify_message_type
from utils.extract_watchlist_structured import extract_watchlist_items
from utils.watchlist_writer import save_watchlist
from utils.version_tracker import is_new_version, compare_watchlists
from utils.token_state_updater import update_token_state
from core.state_manager import load_state, save_state
from core.phase1_logger import log_message
from bots.message_sender_bot import send_message

logger = logging.getLogger(__name__)

async def get_pinned_message_id(client, chat_id):
    try:
        full = await client(GetFullChannelRequest(channel=PeerChannel(chat_id)))
        return full.full_chat.pinned_msg_id
    except Exception as e:
        logger.error(f"❌ خطا در دریافت پیام پین‌شده: {e}")
        return None

async def handle_pinned_message(client, chat_id):
    pinned_id = await get_pinned_message_id(client, chat_id)
    if not pinned_id:
        logger.warning("📭 پیام پین‌شده‌ای یافت نشد.")
        return

    state = load_state()
    previous_id = state.get("pinned_msg_id")

    if pinned_id == previous_id:
        logger.info("⏸ پیام پین‌شده جدید نیست.")
        return

    try:
        message = await client.get_messages(chat_id, ids=pinned_id)
        text = message.message or ""
        msg_type = classify_message_type(text)

        if msg_type != "watchlist":
            logger.info(f"📌 پیام پین‌شده از نوع '{msg_type}' است، نه watchlist.")
            return

        token_items = extract_watchlist_items(text)
        filepath = save_watchlist(token_items, msg_id=pinned_id)

        if not is_new_version(filepath):
            logger.info("🔁 نسخه واچ‌لیست تکراری است.")
            return

        with open("data/watchlists/latest.json", "r", encoding="utf-8") as f1, open(filepath, "r", encoding="utf-8") as f2:
            old_data = f1.read()
            new_data = f2.read()
            diffs = compare_watchlists(json.loads(old_data), json.loads(new_data))

        update_token_state({
            "date": json.loads(new_data).get("date"),
            "tokens": token_items
        })

        state["pinned_msg_id"] = pinned_id
        save_state(state)

        log_message(message.to_dict(), msg_type="watchlist", event_type="pinned")

        await send_message(
            f"📌 واچ‌لیست جدید پین شد و ذخیره شد.\n🔢 توکن‌ها: {len(token_items)}\n📈 تغییرات: {json.dumps(diffs, ensure_ascii=False)}"
        )

        print("✅ پیام پین‌شده جدید با موفقیت پردازش شد.")

    except Exception as e:
        logger.error(f"❌ خطا در تحلیل پیام پین‌شده: {e}")
