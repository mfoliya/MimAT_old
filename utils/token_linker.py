"""
📦 ماژول: token_linker.py
📌 وظیفه: اتصال بین تحلیل ← واچ‌لیست ← سیگنال ← گزارش
"""

import json
from datetime import datetime
from core.state_manager import load_state, save_state

def link_message_to_token(token: str, msg_type: str, msg_id: int) -> dict:
    """
    اتصال پیام تحلیل / سیگنال / گزارش به وضعیت توکن در db_state.json
    """
    token = token.upper().strip()
    state = load_state()
    token_state = state.get(token, {})

    if msg_type == "token_analysis":
        token_state["last_analysis_id"] = msg_id
    elif msg_type == "pump_signal" or msg_type == "signal":
        token_state["last_signal_id"] = msg_id
    elif msg_type == "pump_report":
        token_state["last_report_id"] = msg_id
    else:
        raise ValueError(f"❌ نوع پیام نامعتبر: {msg_type}")

    token_state["last_updated"] = datetime.utcnow().isoformat()
    state[token] = token_state
    save_state(state)
    return token_state

def link_report_to_signal(token: str, report_msg_id: int) -> dict:
    """
    اتصال گزارش پامپ به سیگنال قبلی همان توکن (در صورت وجود)
    """
    token = token.upper().strip()
    state = load_state()
    token_state = state.get(token)

    if not token_state:
        print(f"⚠️ اطلاعاتی برای توکن {token} پیدا نشد.")
        return {}

    last_signal_id = token_state.get("last_signal_id")
    if last_signal_id:
        print(f"🔗 گزارش msg_{report_msg_id} به سیگنال msg_{last_signal_id} متصل شد (توکن {token})")
    else:
        print(f"⚠️ سیگنالی برای توکن {token} وجود ندارد.")

    token_state["last_report_id"] = report_msg_id
    token_state["last_updated"] = datetime.utcnow().isoformat()
    state[token] = token_state
    save_state(state)
    return token_state
