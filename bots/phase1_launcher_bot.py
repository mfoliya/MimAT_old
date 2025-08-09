# bots/phase1_launcher_bot.py
# -*- coding: utf-8 -*-
"""
لانچر یکپارچه فاز ۱ (MimAT) با دکمه‌های تلگرام
- کنترل روشن/خاموش MimAT (scripts/mimat_control.py)
- وضعیت
- اجرای تست‌ها
- بکاپ
- نمایش لاگ‌های اخیر

پیش‌نیاز: pip install telethon
Config: config/config_bot.json با کلیدهای bot_token, chat_id, allowed_user_ids
"""

import asyncio
import json
import os
import re
from datetime import datetime
from telethon import TelegramClient, events, Button

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CONFIG_PATH = os.path.join(ROOT, "config", "config_bot.json")

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    CFG = json.load(f)

BOT_TOKEN = CFG["bot_token"]
TARGET_CHAT_ID = CFG["chat_id"]
ALLOWED = set(CFG.get("allowed_user_ids", []))

# برای کار با Bot Token نیازی به api_id/api_hash نیست
client = TelegramClient("bot_phase1_launcher", api_id=0, api_hash="").start(bot_token=BOT_TOKEN)

# --- ابزار اجرای دستور شِل
async def run_cmd(cmd, cwd=ROOT, timeout=120):
    """اجرای امن دستورات و بازگرداندن خروجی کوتاه‌شده."""
    try:
        proc = await asyncio.create_subprocess_shell(
            cmd, cwd=cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT
        )
        try:
            out, _ = await asyncio.wait_for(proc.communicate(), timeout=timeout)
        except asyncio.TimeoutError:
            proc.kill()
            return f"⏱️ تایم‌اوت {timeout}s: {cmd}"
        text = out.decode("utf-8", errors="replace")
        # کوتاه‌سازی خروجی خیلی بلند
        if len(text) > 3500:
            head = text[:2000]
            tail = text[-1200:]
            text = head + "\n...\n" + tail
        return text.strip() or "(خروجی ندارد)"
    except Exception as e:
        return f"❌ خطا در اجرای دستور:\n{cmd}\n— {e}"

# --- اجازه دسترسی
def is_allowed(event):
    user_id = getattr(event.sender, "id", None)
    return (user_id in ALLOWED) if ALLOWED else True  # اگر لیست خالی بود، برای توسعه آزاد است.

# --- منو
def main_keyboard():
    return [
        [Button.text("🔵 روشن MimAT"), Button.text("🔴 خاموش MimAT")],
        [Button.text("🧭 وضعیت"), Button.text("📜 لاگ‌های اخیر")],
        [Button.text("🧪 Full Test"), Button.text("🧰 تست طبقه‌بندی")],
        [Button.text("📌 تست واچ‌لیست"), Button.text("📦 بکاپ")],
        [Button.text("🔁 رفرش منو")]
    ]

WELCOME = (
    "🤖 لانچر یکپارچه MimAT – فاز ۱ آماده‌ست.\n"
    "یکی از دکمه‌ها رو انتخاب کن:"
)

# --- هندلر /start
@client.on(events.NewMessage(pattern=r"^/start$"))
async def start_handler(event):
    if not is_allowed(event):
        return
    await event.respond(WELCOME, buttons=main_keyboard())

# --- هندلر دکمه‌ها (پیام‌های متنی)
@client.on(events.NewMessage())
async def button_handler(event):
    if not is_allowed(event):
        return
    if event.chat_id != TARGET_CHAT_ID:
        # اجازه می‌دهیم در PM هم کار کند؛ اگر فقط گروه مدنظر است، این شرط را سفت‌تر کن.
        pass

    text = (event.raw_text or "").strip()

    if text == "🔁 رفرش منو":
        await event.reply("♻️ منو رفرش شد.", buttons=main_keyboard())
        return

    # 1) کنترل MimAT
    if text == "🔵 روشن MimAT":
        out = await run_cmd("python scripts/mimat_control.py")
        await event.reply(f"▶️ نتیجه روشن کردن:\n\n{out}")
        return

    if text == "🔴 خاموش MimAT":
        # اگر اسکریپت شما سوییچ دارد، می‌توانی آرگومان بدهی. فعلاً خروجی کامل را برمی‌گردانیم.
        out = await run_cmd("python scripts/mimat_control.py")
        await event.reply(f"⏹ نتیجه خاموش کردن:\n\n{out}")
        return

    if text == "🧭 وضعیت":
        # همان کنترل را صدا می‌زنیم تا وضعیت چاپ شود
        out = await run_cmd("python scripts/mimat_control.py")
        await event.reply(f"📊 وضعیت MimAT:\n\n{out}")
        return

    # 2) تست‌ها
    if text == "🧪 Full Test":
        # تلاش برای اجرای رانر کل
        # نام متداول شما: utils/full_test_runner.py – اگر جای دیگر است، همین‌جا عوض کن.
        candidate_cmds = [
            "python utils/full_test_runner.py",
            "python -m utils.full_test_runner",
            "python -m test.full_test_runner",
        ]
        out = None
        for cmd in candidate_cmds:
            out = await run_cmd(cmd, timeout=180)
            if "No module named" not in out and "can't open file" not in out:
                break
        await event.reply(f"🧪 نتیجه Full Test:\n\n{out}")
        return

    if text == "🧰 تست طبقه‌بندی":
        candidate_cmds = [
            "python -m test.test_message_classifier",
            "python test/test_message_classifier.py"
        ]
        out = None
        for cmd in candidate_cmds:
            out = await run_cmd(cmd)
            if "can't open file" not in out and "No module named" not in out:
                break
        await event.reply(f"🔎 نتیجه تست طبقه‌بندی:\n\n{out}")
        return

    if text == "📌 تست واچ‌لیست":
        candidate_cmds = [
            "python -m scripts.test_pinned_live",
            "python scripts/test_pinned_live.py"
        ]
        out = None
        for cmd in candidate_cmds:
            out = await run_cmd(cmd, timeout=180)
            if "can't open file" not in out and "No module named" not in out:
                break
        await event.reply(f"📌 نتیجه تست واچ‌لیست:\n\n{out}")
        return

    # 3) بکاپ
    if text == "📦 بکاپ":
        candidate_cmds = [
            "python scripts/file_backup.py"
        ]
        out = await run_cmd(candidate_cmds[0], timeout=180)
        await event.reply(f"📦 نتیجه بکاپ:\n\n{out}")
        return

    # 4) لاگ‌های اخیر
    if text == "📜 لاگ‌های اخیر":
        # چند خط آخر لاگ اصلی
        # اگر نام لاگ اصلی متفاوت است، این مسیر را عوض کن.
        log_file = os.path.join(ROOT, "logs", "messages_log.csv")
        if not os.path.exists(log_file):
            await event.reply("⚠️ فایل لاگ پیدا نشد: logs/messages_log.csv")
            return
        try:
            tail_out = await run_cmd(f"tail -n 40 {log_file}")
        except Exception as e:
            tail_out = f"❌ خطا در خواندن لاگ: {e}"
        await event.reply(f"📜 ۴۰ خط آخر لاگ:\n\n{tail_out}")
        return

    # اگر متن ناشناس بود، منو را نشان بده
    if text and not text.startswith("/"):
        await event.reply("این گزینه شناخته نشد. از منو انتخاب کن:", buttons=main_keyboard())

# --- اجرای Bot
def main():
    print("🚀 Phase1 Launcher Bot started.")
    client.run_until_disconnected()

if __name__ == "__main__":
    main()
