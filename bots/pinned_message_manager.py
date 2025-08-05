# bots/pinned_message_manager.py

import os
import json
from datetime import datetime
from telethon.tl.functions.channels import GetFullChannelRequest
from utils.message_classifier import classify_message_type

RAW_DIR = "data/raw_messages"

async def handle_pinned_message(client, channel_id):
    try:
        # دریافت اطلاعات کانال
        channel = await client.get_entity(channel_id)

        # واکشی پیام پین‌شده
        full_channel = await client(GetFullChannelRequest(channel=channel))
        pinned_id = full_channel.full_chat.pinned_msg_id

        if not pinned_id:
            print("⚠️ هیچ پیام پین‌شده‌ای وجود ندارد.")
            return

        msg = await client.get_messages(channel, ids=pinned_id)
        msg_text = msg.text or ""
        print(f"\n📌 پیام پین‌شده (ID: {pinned_id}):\n{msg_text}\n")

        # ۱. ذخیره پیام در مسیر raw
        os.makedirs(RAW_DIR, exist_ok=True)
        raw_data = {
            "id": msg.id,
            "date": msg.date.isoformat(),
            "text": msg_text,
            "from_id": str(msg.from_id.channel_id) if hasattr(msg.from_id, "channel_id") else None,
            "pinned": True,
            "via_pinned_manager": True
        }
        raw_path = os.path.join(RAW_DIR, f"msg_{msg.id}.json")
        with open(raw_path, "w", encoding="utf-8") as f:
            json.dump(raw_data, f, ensure_ascii=False, indent=2)
        print(f"💾 پیام در {raw_path} ذخیره شد.")

        # ۲. تشخیص نوع پیام (واچ‌لیست؟ تحلیل؟ غیرمرتبط؟)
        msg_type = classify_message_type(msg_text)
        print(f"🔍 نوع پیام پین‌شده: {msg_type}")

        if msg_type == "watchlist":
            print("✅ این پیام واچ‌لیست است و آماده پردازش‌های بعدی است.")
        else:
            print("ℹ️ این پیام واچ‌لیست نیست. ممکن است تحلیل یا گزارش باشد.")

        # 🔜 در مرحله بعد می‌تونیم msg رو به reaction_engine پاس بدیم

    except Exception as e:
        print(f"❌ خطا در handle_pinned_message: {e}")
