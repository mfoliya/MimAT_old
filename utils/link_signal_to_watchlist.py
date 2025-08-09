# utils/link_signal_to_watchlist.py
# -*- coding: utf-8 -*-
"""
📦 ماژول: link_signal_to_watchlist
🎯 هدف: تطبیق پیام سیگنال با توکن‌های واچ‌لیست بر اساس mint_address (اولویت)،
       سپس dex_url→mint، و در نهایت symbol (در صورت نبودن آدرس).
       خروجی: نتیجه‌ی لینک به‌صورت ساختاریافته + قلاب‌هایی برای به‌روزرسانی/لاگ.

وابستگی‌ها و همراستایی:
- utils/watchlist_writer.py  (واچ‌لیست شامل mint_address)
- utils/extract_mint_from_dex_url.py (گرفتن mint از لینک Dexscreener)
- core/reaction_engine.py    (صدا می‌زند تا سیگنال را لینک کند)
- utils/token_linker.py      (در صورت تمایل جهت ثبت لینک)
- core/log_register.py       (ثبت رویداد)
"""

import os
import re
import json
from dataclasses import dataclass
from typing import Optional, Dict, Any, List, Tuple

from utils.extract_mint_from_dex_url import get_mint_from_dex_url

# اختیاری: اگر بخواهید همین‌جا بعد از لینک، ثبت هم انجام شود، این دو را آنکامنت کنید.
# from utils.token_linker import link_message_to_token
# from core.log_register import register_log

WATCHLIST_DIR = "data/watchlists"

# ---------------------------
# داده‌ی خروجی
# ---------------------------
@dataclass
class LinkOutcome:
    success: bool
    reason: str
    signal_msg_id: Optional[int] = None
    symbol: Optional[str] = None
    mint_address: Optional[str] = None
    watchlist_date: Optional[str] = None
    watchlist_file: Optional[str] = None
    matched_token: Optional[Dict[str, Any]] = None  # رکورد کامل توکن از واچ‌لیست (symbol, dex_url, mint_address, ...)

# ---------------------------
# استخراج‌ها از متن سیگنال
# ---------------------------
_MINT_RE = re.compile(r'(?:CA|Contract\s*Address|آدرس\s*کانترکت|کانترکت)\s*[:：]?\s*`?([A-Za-z0-9]{25,})`?', re.IGNORECASE)
_SYMBOL_RE = re.compile(r"#([A-Za-z0-9_]{2,32})")
_DEX_URL_RE = re.compile(r"https?://dexscreener\.com/solana/[A-Za-z0-9]+")

def extract_mint_from_text(text: str) -> Optional[str]:
    if not text:
        return None
    m = _MINT_RE.search(text)
    return m.group(1) if m else None

def extract_symbol_from_text(text: str) -> Optional[str]:
    if not text:
        return None
    m = _SYMBOL_RE.search(text)
    return m.group(1).upper() if m else None

def extract_dex_url_from_text(text: str) -> Optional[str]:
    if not text:
        return None
    m = _DEX_URL_RE.search(text)
    return m.group(0) if m else None

# ---------------------------
# بارگذاری آخرین واچ‌لیست
# ---------------------------
def _load_latest_watchlist() -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    آخرین فایل json در data/watchlists را برمی‌گرداند (با مرتب‌سازی اسمی).
    خروجی: (payload, filepath)
    """
    if not os.path.isdir(WATCHLIST_DIR):
        return None, None
    files = [os.path.join(WATCHLIST_DIR, f) for f in os.listdir(WATCHLIST_DIR) if f.endswith(".json")]
    if not files:
        return None, None
    files.sort()
    latest = files[-1]
    try:
        with open(latest, "r", encoding="utf-8") as f:
            payload = json.load(f)
        return payload, latest
    except Exception:
        return None, None

# ---------------------------
# ایندکس‌سازی واچ‌لیست
# ---------------------------
def _index_watchlist_tokens(tokens: List[Dict[str, Any]]):
    """
    ساخت دو ایندکس:
      - بر اساس mint_address
      - بر اساس symbol
    """
    by_mint: Dict[str, Dict[str, Any]] = {}
    by_symbol: Dict[str, List[Dict[str, Any]]] = {}

    for t in tokens or []:
        sym = (t.get("symbol") or t.get("token") or "").upper()
        mint = (t.get("mint_address") or "").strip()
        if mint:
            by_mint[mint] = t
        if sym:
            by_symbol.setdefault(sym, []).append(t)

    return by_mint, by_symbol

# ---------------------------
# منطق تطبیق
# ---------------------------
def _match_by_mint(mint: str, by_mint: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    return by_mint.get((mint or "").strip())

def _match_by_symbol(symbol: str, by_symbol: Dict[str, List[Dict[str, Any]]]) -> Optional[Dict[str, Any]]:
    lst = by_symbol.get((symbol or "").upper(), [])
    if len(lst) == 1:
        return lst[0]
    # مبهم یا یافت نشد
    return None

# ---------------------------
# API اصلی
# ---------------------------
def link_signal_to_watchlist(signal_text: str, signal_msg_id: Optional[int] = None) -> LinkOutcome:
    """
    ورودی:
      - signal_text: متن پیام سیگنال
      - signal_msg_id: آیدی پیام سیگنال (برای ثبت دقیق‌تر)
    خروجی: LinkOutcome

    اولویت تطبیق:
      1) mint از متن سیگنال
      2) dex_url از متن → mint از Dexscreener
      3) symbol از متن → اگر در واچ‌لیست یکتا بود
    """
    # 1) آخرین واچ‌لیست
    watchlist, fp = _load_latest_watchlist()
    if not watchlist:
        return LinkOutcome(False, "no_watchlist", signal_msg_id=signal_msg_id)

    tokens = watchlist.get("tokens", [])
    if not tokens:
        return LinkOutcome(False, "empty_watchlist", signal_msg_id=signal_msg_id, watchlist_file=fp, watchlist_date=watchlist.get("date"))

    by_mint, by_symbol = _index_watchlist_tokens(tokens)

    # 2) تلاش برای پیدا کردن mint از خود متن
    mint = extract_mint_from_text(signal_text)
    symbol = extract_symbol_from_text(signal_text)

    # 2-الف) اگر mint در متن بود → تطبیق مستقیم
    if mint:
        matched = _match_by_mint(mint, by_mint)
        if matched:
            out = LinkOutcome(
                True, "matched_by_mint",
                signal_msg_id=signal_msg_id,
                symbol=(matched.get("symbol") or matched.get("token") or "").upper() or symbol,
                mint_address=mint,
                watchlist_date=watchlist.get("date"),
                watchlist_file=fp,
                matched_token=matched
            )
            # ✅ اگر لازم بود ثبت لینک/لاگ:
            # link_message_to_token(out.symbol, "pump_signal", signal_msg_id)
            # register_log(signal_msg_id, "signal_linked", "pump_signal", f"{out.symbol} | {mint}")
            return out
        else:
            # mint در واچ‌لیست نیست
            return LinkOutcome(False, "mint_not_in_watchlist", signal_msg_id=signal_msg_id, mint_address=mint, symbol=symbol,
                               watchlist_date=watchlist.get("date"), watchlist_file=fp)

    # 3) اگر mint نبود، ببین dex_url در متن هست؟
    dex_url = extract_dex_url_from_text(signal_text)
    if dex_url:
        try:
            mint_from_url = get_mint_from_dex_url(dex_url)
        except Exception:
            mint_from_url = None

        if mint_from_url:
            matched = _match_by_mint(mint_from_url, by_mint)
            if matched:
                out = LinkOutcome(
                    True, "matched_by_dexurl_mint",
                    signal_msg_id=signal_msg_id,
                    symbol=(matched.get("symbol") or matched.get("token") or "").upper() or symbol,
                    mint_address=mint_from_url,
                    watchlist_date=watchlist.get("date"),
                    watchlist_file=fp,
                    matched_token=matched
                )
                # link_message_to_token(out.symbol, "pump_signal", signal_msg_id)
                # register_log(signal_msg_id, "signal_linked", "pump_signal", f"{out.symbol} | {mint_from_url}")
                return out
            else:
                return LinkOutcome(False, "mint_from_url_not_in_watchlist", signal_msg_id=signal_msg_id,
                                   mint_address=mint_from_url, symbol=symbol,
                                   watchlist_date=watchlist.get("date"), watchlist_file=fp)

    # 4) در نهایت اگر سمبل هست و یکتا باشد
    if symbol:
        matched = _match_by_symbol(symbol, by_symbol)
        if matched:
            out = LinkOutcome(
                True, "matched_by_symbol",
                signal_msg_id=signal_msg_id,
                symbol=(matched.get("symbol") or matched.get("token") or "").upper(),
                mint_address=(matched.get("mint_address") or None),
                watchlist_date=watchlist.get("date"),
                watchlist_file=fp,
                matched_token=matched
            )
            # link_message_to_token(out.symbol, "pump_signal", signal_msg_id)
            # register_log(signal_msg_id, "signal_linked", "pump_signal", f"{out.symbol} | symbol_only")
            return out
        else:
            return LinkOutcome(False, "symbol_ambiguous_or_not_found", signal_msg_id=signal_msg_id, symbol=symbol,
                               watchlist_date=watchlist.get("date"), watchlist_file=fp)

    # هیچ سرنخی برای تطبیق پیدا نشد
    return LinkOutcome(False, "no_signal_keys", signal_msg_id=signal_msg_id,
                       watchlist_date=watchlist.get("date"), watchlist_file=fp)


# ---------------------------
# تست سریع
# ---------------------------
if __name__ == "__main__":
    # نمونه‌های ساختگی
    sample_watchlist = {
        "date": "2025-08-09",
        "tokens": [
            {"symbol": "SPARK", "dex_url": "https://dexscreener.com/solana/3mgx...", "mint_address": "SPARKMINTADDRESS"},
            {"symbol": "HOUSE", "dex_url": "https://dexscreener.com/solana/Gj5t...", "mint_address": "HOUSEMINTADDRESS"},
        ]
    }
    os.makedirs(WATCHLIST_DIR, exist_ok=True)
    tmp_fp = os.path.join(WATCHLIST_DIR, "watchlist_2025-08-09.json")
    with open(tmp_fp, "w", encoding="utf-8") as f:
        json.dump(sample_watchlist, f, ensure_ascii=False, indent=2)

    # 1) با CA
    t1 = "#SPARK\nCA: `SPARKMINTADDRESS`"
    print(link_signal_to_watchlist(t1, 1001))

    # 2) با Symbol فقط (یکتا)
    t2 = "سیگنال قوی روی #HOUSE"
    print(link_signal_to_watchlist(t2, 1002))

    # 3) بدون هیچ سرنخ
    t3 = "فرصت خرید خوب"
    print(link_signal_to_watchlist(t3, 1003))
