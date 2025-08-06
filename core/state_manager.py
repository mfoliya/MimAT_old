# core/state_manager.py
import os
import json
from datetime import datetime

STATE_PATH = "data/state/db_state.json"
os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)

def load_state():
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        return get_default_state()

def get_default_state():
    return {
        "latest_watchlist": None,
        "expected_watchlist_window": {
            "start": "23:30",
            "end": "00:15",
            "status": "waiting"  # waiting / received / missed
        }
    }

def save_state(state):
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def ensure_expected_watchlist_window(state):
    if "expected_watchlist_window" not in state:
        state["expected_watchlist_window"] = {
            "start": "23:30",
            "end": "00:15",
            "status": "waiting"
        }

def mark_watchlist_received(timestamp: str):
    state = load_state()
    ensure_expected_watchlist_window(state)

    state["latest_watchlist"] = {
        "received_at": timestamp,
        "status": "received"
    }
    state["expected_watchlist_window"]["status"] = "received"
    save_state(state)

def mark_watchlist_missed():
    state = load_state()
    ensure_expected_watchlist_window(state)

    state["expected_watchlist_window"]["status"] = "missed"
    save_state(state)

# تست سریع در اجرای مستقیم
if __name__ == "__main__":
    print("🔄 وضعیت فعلی:", load_state())
    mark_watchlist_received(datetime.utcnow().strftime("%Y-%m-%d %H:%M"))  # ✅ اصلاح شده
    print("✅ واچ‌لیست دریافت شد و وضعیت ذخیره شد.")
