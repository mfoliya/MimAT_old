import json
import os
import subprocess
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import pytz

# بارگذاری config
with open("config/config_bot.json", encoding="utf-8") as f:
    config = json.load(f)

BOT_TOKEN = config["bot_token"]
ADMIN_ID = 66824081

START_SCRIPT = "scripts/start_mimat.sh"
STOP_SCRIPT = "scripts/stop_mimat.sh"
SESSION_NAME = "mimat"

# بررسی وضعیت tmux
def check_status():
    result = subprocess.run(
        ["tmux", "has-session", "-t", SESSION_NAME],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    return result.returncode == 0

# دستورات
async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    running = check_status()
    msg = "✅ MimAT روشن است." if running else "🛑 MimAT خاموش است."
    await update.message.reply_text(msg)

async def start_mimat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    subprocess.run(["bash", START_SCRIPT])
    await status(update, context)

async def stop_mimat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    subprocess.run(["bash", STOP_SCRIPT])
    await status(update, context)

async def restart_mimat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    subprocess.run(["bash", STOP_SCRIPT])
    subprocess.run(["bash", START_SCRIPT])
    await status(update, context)

# اجرای ربات
app = ApplicationBuilder().token(BOT_TOKEN).build()

# ست کردن تایم‌زون برای JobQueue
app.job_queue.scheduler.configure(timezone=pytz.timezone("Asia/Tehran"))

app.add_handler(CommandHandler("status", status))
app.add_handler(CommandHandler("start_mimat", start_mimat))
app.add_handler(CommandHandler("stop_mimat", stop_mimat))
app.add_handler(CommandHandler("restart_mimat", restart_mimat))

if __name__ == "__main__":
    print("🚀 ربات کنترل MimAT فعال شد.")
    app.run_polling()
