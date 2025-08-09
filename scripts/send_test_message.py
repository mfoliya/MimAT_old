import sys
import os
import asyncio

sys.path.append(os.path.abspath(".."))  # اگر نیاز بود

from bots.message_sender_bot import send_message

async def main():
    await send_message("✅ تست پیام از Telethon", reply_to_id=None, pin=True)

if __name__ == "__main__":
    asyncio.run(main())
