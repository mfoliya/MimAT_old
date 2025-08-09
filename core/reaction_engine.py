# core/reaction_engine.py
# -*- coding: utf-8 -*-
"""
واکنش هوشمند به پیام‌ها + ذخیره پیام خام + تحلیل + لاگ + ارسال به گروه تستی

همراستا با:
- utils/extract_watchlist_structured.py
- utils/extract_dex_links_from_watchlist.py
- utils/watchlist_writer.py (resolve_mint=True → تزریق خودکار mint_address)
- utils/link_signal_to_watchlist.py (لینک سیگنال به آخرین واچ‌لیست)
- utils/contract_address_validator.py (اعتبارسنجی و نرمال‌سازی آدرس کانترکت/مینت)
"""

import os
import re
import json
import logging
import traceback
from datetime import datetime, timezone

from telethon import TelegramClient

from utils.message_classifier import classify_message_type
from utils.extract_summary import extract_summary
from utils.irrelevant_filter import is_irrelevant_message
from utils.analysis_store import save_token_analysis
from utils.extract_watchlist_structured import extract_watchlist_items
from utils.extract_dex_links_from_watchlist import extract_dex_links_from_watchlist
from utils.watchlist_writer import save_watchlist
from utils.version_tracker import is_new_watchlist_version
from utils.duplicate_detector import is_duplicate
from utils.watchlist_diff_checker import generate_watchlist_diff
from utils.token_linker import link_message_to_token, link_report_to_signal
from utils.link_signal_to_watchlist import link_signal_to_watchlist

from utils.contract_address_validator import validate_address  # 👈 جدید

from core.phase1_logger import log_message
from core.log_register import register_log, log_state_updated, log_raw_saved
from core.state_manager import load_state, save_state, mark_watchlist_received

from bots.message_sender_bot import send_message  # نسخه جدید با قالب‌بندی

logger = logging.getLogger(__name__)

# -----------------------------
# بارگذاری تنظیمات
# -----------------------------
with open("config/config.json", encoding="utf-8") as f:
    config = json.load(f)

api_id = config["api_id"]
api_hash = config["api_hash"]
session_name = config["session_name"]
channel_id = config["channel_id"]     # منبع (کانال میم‌کوین‌یاب)
chat_id = config["chat_id"]           # مقصد (گروه تستی)

RAW_DIR = "data/raw_messages"
WATCHLIST_DIR = "data/watchlists"
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(WATCHLIST_DIR, exist_ok=True)

# -----------------------------
# ذخیره پیام خام (اتمیک)
# -----------------------------
def save_raw_message(message_obj, event_type: str = "new") -> None:
    msg_id = getattr(message_obj, "id", None)
    if not msg_id:
        return
    file_path = os.path.join(RAW_DIR, f"msg_{msg_id}.json")
    try:
        raw_dict = message_obj.to_dict() if hasattr(message_obj, "to_dict") else {}
    except Exception:
        raw_dict = {}

    data = {
        "id": msg_id,
        "date": str(getattr(message_obj, "date", "")),
        "event_type": event_type,
        "text": getattr(message_obj, "message", ""),
        "raw_data": json.loads(json.dumps(raw_dict, default=str)),
    }
    tmp_path = f"{file_path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, file_path)
    log_raw_saved(msg_id)

# -----------------------------
# فوروارد پیام اصلی (اختیاری)
# -----------------------------
async def forward_original_message(msg_id: int):
    """
    فوروارد امن با API سطح‌بالای Telethon.
    برای پایداری از forward_messages استفاده می‌کنیم.
    """
    try:
        async with TelegramClient(session_name, api_id, api_hash) as client:
            res = await client.forward_messages(entity=chat_id, messages=msg_id, from_peer=channel_id)
            if isinstance(res, list) and res:
                return res[0].id
            elif getattr(res, "id", None):
                return res.id
    except Exception as e:
        logger.warning(f"❌ فوروارد ناموفق: {e}")
    return None

# -----------------------------
# استخراج‌های کمکی از متن
# -----------------------------
def extract_contract_address(text: str):
    """
    نمونه‌های رایج:
      - "Contract Address: xxx"
      - "CA: xxx"
      - "آدرس کانترکت: xxx"
    حداقل طول 25 کاراکتر گذاشته شده چون آدرس‌های Solana ~۴۴ کاراکتر و EVM با 0x... 42 کاراکتر است.
    """
    pattern = r'(?:آدرس\s*کانترکت|کانترکت|Contract\s*Address|CA)\s*[:：]\s*`?([A-Za-z0-9]{25,}|0x[0-9A-Fa-f]{40})`?'
    m = re.search(pattern, text or "")
    return m.group(1) if m else None

def extract_token_name(text: str):
    m = re.search(r"#([A-Za-z0-9_]{2,20})", text or "")
    return m.group(1).upper() if m else None

# -----------------------------
# ادغام لینک‌های دکس داخل ساختار واچ‌لیست (اگر جاافتاده باشد)
# -----------------------------
def _merge_dex_links_into_tokens(watchlist_data: dict, raw_text: str) -> dict:
    tokens = watchlist_data.get("tokens", []) or []
    if not tokens:
        return watchlist_data

    extracted = extract_dex_links_from_watchlist(raw_text or "")
    link_map = {item["symbol"].upper(): item["dex_url"] for item in extracted if item.get("symbol") and item.get("dex_url")}

    changed = False
    for t in tokens:
        sym = (t.get("symbol") or t.get("token") or "").upper()
        if sym and not t.get("dex_url") and sym in link_map:
            t["dex_url"] = link_map[sym]
            changed = True

    if changed:
        watchlist_data["tokens"] = tokens
    return watchlist_data

# -----------------------------
# Helper: ارزیابی و نرمال‌سازی آدرس کانترکت/مینت
# -----------------------------
def _validate_and_normalize_contract(raw: str):
    """
    ورودی: آدرس خام استخراج‌شده از متن
    خروجی: (normalized, chain, valid, reason)
    """
    if not raw:
        return None, None, False, "empty"

    try:
        res = validate_address(raw, chain_hint=None)  # خودش حدس می‌زند
    except Exception as e:
        return None, None, False, f"validator_error: {e}"

    if not getattr(res, "is_valid", False):
        return None, getattr(res, "chain", None), False, getattr(res, "reason", "invalid")

    normalized = getattr(res, "normalized", None) or raw
    chain = getattr(res, "chain", None)
    return normalized, chain, True, None

# -----------------------------
# واکنش به واچ‌لیست
# -----------------------------
async def handle_watchlist_message(message, event_type: str = "new", is_edit: bool = False):
    msg_id = message.id
    text = message.message or ""
    save_raw_message(message, event_type)

    # 1) استخراج ساختاریافته
    watchlist_data = extract_watchlist_items(text, msg_id)

    # 2) تزریق لینک‌های دکس اگر جاافتاده
    watchlist_data = _merge_dex_links_into_tokens(watchlist_data, text)

    structured_tokens = watchlist_data.get("tokens", []) or []
    date = watchlist_data.get("date")

    # 3) کنترل نسخه‌ی جدید
    if not structured_tokens or not is_new_watchlist_version(structured_tokens):
        register_log(msg_id, "watchlist_ignored", "watchlist", "not new version or empty tokens")
        return

    # 4) ذخیره + تزریق خودکار mint_address
    try:
        save_watchlist(watchlist_data, message_id=msg_id, resolve_mint=True)
        register_log(msg_id, "watchlist_saved", "watchlist", f"{len(structured_tokens)} tokens | {date}")
    except Exception as e:
        register_log(msg_id, "watchlist_save_failed", "watchlist", str(e))
        logger.warning(f"watchlist save failed: {e}")

    # 5) Diff دو نسخه‌ی آخر (در صورت وجود)
    try:
        from glob import glob
        files = sorted(glob(os.path.join(WATCHLIST_DIR, "*.json")))
        if len(files) >= 2:
            with open(files[-2], encoding="utf-8") as f1, open(files[-1], encoding="utf-8") as f2:
                generate_watchlist_diff(json.load(f1), json.load(f2))
    except Exception as e:
        logger.debug(f"watchlist diff skipped: {e}")

    # 6) به‌روزرسانی state
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    try:
        mark_watchlist_received(ts)
    except Exception:
        pass

    st = load_state() or {}
    st["last_watchlist_msg_id"] = msg_id
    st["last_watchlist_date"] = date
    st["tokens_tracked"] = len(structured_tokens)
    save_state(st)
    log_state_updated(msg_id, summary=f"watchlist received | {len(structured_tokens)} tokens | {date}")

    # 7) ارسال به گروه تستی (پین شود)
    await send_message("watchlist", text, extra={"date": date}, pin=True, is_edit=is_edit)

# -----------------------------
# بروزرسانی state پس از لینک سیگنال
# -----------------------------
def _update_state_on_signal_link(outcome, msg_id: int):
    """
    outcome: LinkOutcome از link_signal_to_watchlist
    """
    try:
        st = load_state() or {}
        tokens = st.setdefault("tokens", {})  # dict
        mint_key = (outcome.mint_address or "").strip() or f"SYMBOL::{outcome.symbol or 'UNKNOWN'}"

        tk = tokens.setdefault(mint_key, {})
        tk["symbol"] = outcome.symbol or tk.get("symbol")
        tk["mint_address"] = outcome.mint_address or tk.get("mint_address")
        tk["last_signal_msg_id"] = msg_id
        tk["last_signal_at"] = datetime.utcnow().isoformat()
        tk["last_signal_reason"] = outcome.reason  # matched_by_mint / matched_by_dexurl_mint / matched_by_symbol

        # ایندکس‌های کمکی برای جستجو
        by_symbol = st.setdefault("index_by_symbol", {})
        if outcome.symbol:
            by_symbol[outcome.symbol] = mint_key
        by_mint = st.setdefault("index_by_mint", {})
        if outcome.mint_address:
            by_mint[outcome.mint_address] = mint_key

        save_state(st)
        log_state_updated(msg_id, summary=f"signal linked → {outcome.symbol or 'UNK'} | {outcome.mint_address or 'no-mint'} | {outcome.reason}")
        register_log(msg_id, "signal_linked", "pump_signal", f"{outcome.symbol or 'UNK'} | {outcome.mint_address or '-'} | {outcome.reason}")
    except Exception as e:
        logger.warning(f"state update on signal failed: {e}")

# -----------------------------
# واکنش کلی به هر پیام
# -----------------------------
async def handle_message(message, pinned_msg_id: int = None, event_type: str = "new"):
    try:
        text = message.message or ""
        msg_id = message.id
        is_edit = (event_type == "edit")

        # 0) فیلتر پیام‌های نامرتبط
        if is_irrelevant_message(text):
            register_log(msg_id, "ignored_irrelevant", "filter", "irrelevant message")
            return

        # 1) طبقه‌بندی و استخراج‌های پایه
        msg_type = classify_message_type(text)
        summary = extract_summary(text)
        contract = extract_contract_address(text)
        token_name = extract_token_name(text)

        # 1.1) اعتبارسنجی/نرمال‌سازی آدرس (در صورت وجود)
        contract_norm, contract_chain, contract_ok, contract_reason = (None, None, False, None)
        if contract:
            contract_norm, contract_chain, contract_ok, contract_reason = _validate_and_normalize_contract(contract)
            if not contract_ok:
                register_log(msg_id, "contract_invalid", "validation", f"{contract} → {contract_reason}")

        # 2) کنترل تکراری‌ها برای برخی انواع
        if msg_type in ["token_analysis", "pump_signal"] and is_duplicate(msg_id):
            register_log(msg_id, "duplicate_skipped", msg_type, "already processed")
            return

        # 3) مسیرها
        if msg_type == "token_analysis" and token_name:
            save_token_analysis(token_name, text, msg_id, event_type)
            link_message_to_token(token_name, "token_analysis", msg_id)
            register_log(msg_id, "analysis_saved", "token_analysis", token_name)

        elif msg_type == "pump_signal":
            # --- لینک سیگنال به واچ‌لیست (Mint>DexURL->Mint>Symbol)
            outcome = link_signal_to_watchlist(text, msg_id)
            if outcome.success:
                _update_state_on_signal_link(outcome, msg_id)
                # برای سازگاری با گزارش‌های بعدی، همچنان لینک سطح نام/نوع را ثبت می‌کنیم
                link_message_to_token(outcome.symbol or token_name or "UNKNOWN", "pump_signal", msg_id)
            else:
                register_log(msg_id, "signal_link_failed", "pump_signal", outcome.reason)

                # ✳️ اگر CA معتبر داریم، آن را در state ایندکس کن (حتی اگر هنوز به واچ‌لیست وصل نشد)
                try:
                    if contract_ok and (contract_chain == "solana" or contract_chain == "evm"):
                        st = load_state() or {}
                        tokens = st.setdefault("tokens", {})
                        mint_key = contract_norm  # برای سولانا همان mint است؛ برای EVM هم کلید قرارداد
                        tk = tokens.setdefault(mint_key, {})
                        if token_name:
                            tk.setdefault("symbol", token_name)
                        tk["mint_address"] = mint_key
                        tk["last_signal_msg_id"] = msg_id
                        tk["last_signal_at"] = datetime.utcnow().isoformat()
                        tk["last_signal_reason"] = f"indexed_by_contract_auto ({contract_chain})"

                        st.setdefault("index_by_mint", {})[mint_key] = mint_key
                        if token_name:
                            st.setdefault("index_by_symbol", {})[token_name] = mint_key

                        save_state(st)
                        log_state_updated(msg_id, summary=f"indexed by contract {contract_chain} | {mint_key}")
                        register_log(msg_id, "signal_indexed_by_contract", "pump_signal", f"{token_name or '-'} | {mint_key}")
                except Exception as e:
                    logger.warning(f"index by contract failed: {e}")

        elif msg_type == "pump_report" and token_name:
            link_message_to_token(token_name, "pump_report", msg_id)
            link_report_to_signal(token_name, msg_id)
            register_log(msg_id, "report_linked", "pump_report", token_name)

        elif msg_type == "watchlist":
            await handle_watchlist_message(message, event_type, is_edit)
            return  # مسیر واچ‌لیست خودش ارسال/لاگ را انجام داده

        # 4) ذخیره‌ی خام همه‌ی موارد غیر واچ‌لیست
        save_raw_message(message, event_type)

        # 5) ارسال به گروه تستی برای انواع مرتبط
        if msg_type in ["token_analysis", "pump_signal", "pump_report", "watchlist_report"]:
            extra_payload = {
                "symbol": token_name,
                "date": datetime.now().strftime("%Y-%m-%d"),
            }

            # اگر outcome از سیگنال داریم، mint/symbol دقیق‌تر را هم بفرست
            try:
                if msg_type == "pump_signal" and 'outcome' in locals() and outcome.success:
                    extra_payload.update({
                        "symbol": outcome.symbol or token_name,
                        "mint": outcome.mint_address,
                        "link_reason": outcome.reason,
                    })
            except Exception:
                pass

            # افزودن اطلاعات آدرس (در صورت وجود)
            if contract:
                extra_payload.update({
                    "contract_raw": contract,
                    "contract_ok": contract_ok,
                    "contract_chain": contract_chain,
                    "contract_normalized": contract_norm if contract_ok else None,
                    "contract_error": None if contract_ok else contract_reason,
                })

            await send_message(
                msg_type,
                text,
                extra=extra_payload,
                is_edit=is_edit
            )

        # 6) لاگ فاز ۱
        log_message({
            "msg_id": msg_id,
            "msg_type": msg_type,
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "token_name": token_name,
            "summary": summary,
            "has_contract": bool(contract),
            "contract_ok": bool(contract_ok),
            "contract_chain": contract_chain,
        })

    except Exception:
        logger.error(f"❌ خطا در reaction_engine:\n{traceback.format_exc()}")
        try:
            register_log(getattr(message, "id", -1), "reaction_exception", "engine", "see error log")
        except Exception:
            pass
