# bots/pinned_message_manager.py

from telethon.tl.functions.channels import GetFullChannel
from telethon.tl.types import PeerChannel

async def get_pinned_message_id(client, chat_id):
    try:
        full = await client(GetFullChannel(channel=PeerChannel(chat_id)))
        return full.full_chat.pinned_msg_id
    except Exception as e:
        print(f"❌ خطا در get_pinned_message_id: {e}")
        return None
