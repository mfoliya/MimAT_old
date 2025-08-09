# utils/watchlist_writer.py
# -*- coding: utf-8 -*-
"""
نوشتن نسخه‌های واچ‌لیست به‌صورت ساختاریافته، پایدار و قابل ردیابی
- اتمیک‌نویسی
- نسخه‌گذاری در صورت تغییر
- نرمال‌سازی توکن‌ها
- تزریق خودکار mint_address از روی dex_url (اختیاری)

همراستا با:
- extract_dex_links_from_watchlist.py
- extract_mint_from_dex_url.py
"""

import os
import json
import hashlib
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any, Optional, List
import tempfile
import shutil
import pytz

# ✅ برای گرفتن Mint از Dexscreener
#   این تابع را از utils/extract_mint_from_dex_url.py ایمپورت می‌کنیم
from utils.extract_mint_from_dex_url import get_mint_from_dex_url

LOCAL_TZ = pytz.timezone("Asia/Tehran")  # تایم‌زون هماهنگ

# =========================
# Data Structures
# =========================

@dataclass
class SaveResult:
    path: str
    written: bool
    versioned: bool
    reason: str
    tokens_count: int
    filename_date: str
    message_id: Optional[int]

# =========================
# Helpers
# =========================

def _now_local_dt() -> datetime:
    return datetime.now(LOCAL_TZ)

def _normalize_date(date_str: Optional[str]) -> str:
    """
    ورودی می‌تواند:
    - ISO با Z یا offset
    - yyyy-mm-dd
    - None → تاریخ امروز تهران
    """
    if date_str:
        try:
            if "T" in date_str:
                dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                return dt.date().isoformat()
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except Exception:
            pass
    return _now_local_dt().date().isoformat()

def _atomic_write_json(path: str, payload: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    dir_ = os.path.dirname(path)
    with tempfile.NamedTemporaryFile("w", delete=False, dir=dir_, encoding="utf-8") as tmp:
        json.dump(payload, tmp, ensure_ascii=False, indent=2)
        tmp.flush()
        os.fsync(tmp.fileno())
        tmp_path = tmp.name
    shutil.move(tmp_path, path)

def _read_json(path: str) -> Optional[Dict[str, Any]]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def _build_filename(date_str: str, message_id: Optional[int], timestamp_for_version: Optional[datetime]) -> str:
    if message_id:
        return f"watchlist_{date_str}_msg{message_id}.json"
    if timestamp_for_version is not None:
        tpart = timestamp_for_version.strftime("%H-%M-%S")
        return f"watchlist_{date_str}T{tpart}.json"
    return f"watchlist_{date_str}.json"

def _tokens_count(watchlist_data: Dict[str, Any]) -> int:
    tokens = watchlist_data.get("tokens", [])
    return len(tokens) if isinstance(tokens, list) else 0

# ---------- Token normalization & fingerprint ----------

def _normalize_token_entry(raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    ورودی‌های احتمالی:
      - symbol | token (یکی از این‌ها)
      - dex_url (اختیاری)
      - mint_address (اختیاری)
      - risk_level, tags, notes, ... (اختیاری)
    خروجی استاندارد:
      {
        "symbol": "...",
        "dex_url": "...|None",
        "mint_address": "...|None",
        ... سایر فیلدها بدون تغییر
      }
    """
    out = dict(raw or {})
    # هم‌نام‌سازی
    symbol = out.get("symbol") or out.get("token") or ""
    out["symbol"] = (symbol or "").strip().upper()

    # فیلدهای اصلی
    out["dex_url"] = (out.get("dex_url") or None)
    out["mint_address"] = (out.get("mint_address") or None)

    return out

def _normalize_tokens_list(tokens: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    normed = [_normalize_token_entry(t) for t in (tokens or [])]
    # مرتب‌سازی بر اساس symbol برای fingerprint پایدار
    normed.sort(key=lambda t: t.get("symbol", ""))
    return normed

def _content_fingerprint(watchlist_data: Dict[str, Any]) -> str:
    """
    Fingerprint فقط وابسته به date و tokens (نرمال‌شده) است تا تغییرات واقعی نسخه بدهند.
    """
    base = {
        "date": _normalize_date(watchlist_data.get("date")),
        "tokens": _normalize_tokens_list(watchlist_data.get("tokens", [])),
    }
    raw = json.dumps(base, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

# ---------- Enrichment (mint_address) ----------

def _inject_mints_if_needed(tokens: List[Dict[str, Any]], resolve_mint: bool = True, per_token_timeout: float = 10.0) -> List[Dict[str, Any]]:
    """
    اگر resolve_mint=True باشد، برای هر توکنی که dex_url دارد و mint_address ندارد،
    با استفاده از get_mint_from_dex_url مقدار mint_address پر می‌شود.
    """
    if not resolve_mint:
        return tokens

    enriched: List[Dict[str, Any]] = []
    for t in tokens:
        item = dict(t)
        if (not item.get("mint_address")) and item.get("dex_url"):
            try:
                # get_mint_from_dex_url داخلی خودش timeout دارد؛ اگر خواستی می‌شود اضافه‌اش کرد.
                mint = get_mint_from_dex_url(item["dex_url"])
                if mint:
                    item["mint_address"] = mint
            except Exception as e:
                # بی‌سروصدا عبور می‌کنیم؛ لاگ‌گیری می‌تواند در لایه بالاتر انجام شود
                item.setdefault("_errors", []).append(f"mint_lookup_failed:{e}")
        enriched.append(item)
    return enriched

# =========================
# Public API
# =========================

def save_watchlist(
    watchlist_data: Dict[str, Any],
    output_dir: str = "data/watchlists",
    message_id: Optional[int] = None,
    resolve_mint: bool = True
) -> SaveResult:
    """
    ذخیره واچ‌لیست. اگر فایلی با همان تاریخ قبلاً باشد و محتوا تغییر کند، نسخه زمان‌دار می‌سازد.

    پارامترها:
      - watchlist_data: دیکشنری شامل حداقل
            {
              "date": "YYYY-MM-DD" | ISO | None,
              "tokens": [
                 {"symbol"/"token": "SPARK", "dex_url": "...", "mint_address": None, ...},
                 ...
              ]
            }
      - message_id: اگر واچ‌لیست از پیام پین‌شده آمده، این مقدار باعث می‌شود نام فایل msgIDدار ساخته شود.
      - resolve_mint: در صورت True تلاش می‌کند mint_address را از dex_url پیدا کند.

    خروجی:
      SaveResult
    """
    os.makedirs(output_dir, exist_ok=True)

    # 1) Normalization
    date_for_filename = _normalize_date(watchlist_data.get("date"))
    tokens_raw = watchlist_data.get("tokens", [])
    tokens_norm = _normalize_tokens_list(tokens_raw)

    # 2) Enrichment (optional)
    tokens_final = _inject_mints_if_needed(tokens_norm, resolve_mint=resolve_mint)

    # 3) Payload نهایی برای ذخیره
    payload = dict(watchlist_data)
    payload["date"] = date_for_filename
    payload["tokens"] = tokens_final
    payload.setdefault("meta", {})
    payload["meta"]["saved_at"] = _now_local_dt().isoformat()
    if message_id is not None:
        payload["meta"]["message_id"] = message_id

    # 4) Candidate path
    candidate = os.path.join(output_dir, _build_filename(date_for_filename, message_id=message_id, timestamp_for_version=None))

    # 5) Duplicate / versioning logic (با استفاده از fingerprint پایدار)
    new_fp = _content_fingerprint(payload)

    if os.path.exists(candidate):
        old = _read_json(candidate)
        old_fp = _content_fingerprint(old) if old else None
        if old_fp == new_fp:
            return SaveResult(candidate, False, False, "duplicate_content", _tokens_count(payload), date_for_filename, message_id)

        # محتوا عوض شده → نسخه‌گذاری
        ts_local = _now_local_dt()
        versioned_name = _build_filename(date_for_filename, None, ts_local)
        versioned_path = os.path.join(output_dir, versioned_name)
        _atomic_write_json(versioned_path, payload)
        return SaveResult(versioned_path, True, True, "content_changed_versioned", _tokens_count(payload), date_for_filename, message_id)

    # اولین بار → نوشتن کاندید
    _atomic_write_json(candidate, payload)
    return SaveResult(candidate, True, False, "new_file_written", _tokens_count(payload), date_for_filename, message_id)

# =========================
# Quick self test
# =========================
if __name__ == "__main__":
    # نمونه‌ی حداقلی همراستا با خروجی extract_dex_links_from_watchlist
    sample = {
        "date": None,  # امروز
        "tokens": [
            {"symbol": "SPARK", "dex_url": "https://dexscreener.com/solana/3mgxf9VVDd82E75bovuAJPS1wYmJoZCAo4MB6zpQDjnv"},
            {"token": "HOUSE", "dex_url": "https://dexscreener.com/solana/Gj5t6KjTw3gWW7SrMHEi1ojCkaYHyvXwA8DkVPRgZQ3k"},
            {"symbol": "RFC"}  # بدون لینک → mint پر نمی‌شود
        ]
    }
    res = save_watchlist(sample, output_dir="data/watchlists", message_id=12345, resolve_mint=True)
    print("✅ SaveResult:", res)
