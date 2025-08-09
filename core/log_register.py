# core/log_register.py
# -*- coding: utf-8 -*-
"""
📦 ماژول: log_register.py
📌 شرح: ثبت تمام رویدادهای مهم سیستم در فایل CSV جهت رهگیری و دیباگ
📁 خروجی: logs/messages_log.csv

نکات:
- ترتیب و نام ستون‌ها دقیقاً مطابق نسخهٔ قبلی حفظ شده تا ابزارهای فعلی (awk و ...) بدون تغییر کار کنند.
- نوشتن با قفل فایل (fcntl) انجام می‌شود تا در اجراهای هم‌زمان، خطوط با هم قاطی نشوند.
- خلاصه (summary) به‌صورت امن کوتاه می‌شود و کاراکترهای کنترلی/سطر جدید حذف می‌شوند.
- هِلپرهای آماده برای لاگ‌های پرتکرار (مثل watchlist_saved و error) اضافه شده‌اند.
"""

from __future__ import annotations

import csv
import os
import sys
import unicodedata
from datetime import datetime, timezone
from typing import Optional

LOG_PATH = "logs/messages_log.csv"

# ⚠️ ترتیب فیلدها را تغییر ندهید (سازگاری با ابزارهای فعلی)
FIELDNAMES = [
    "timestamp",        # زمان UTC (ISO 8601)
    "message_id",       # ID پیام (در صورت وجود)
    "event_type",       # نوع رویداد (مثلاً: watchlist_saved، state_updated)
    "classification",   # طبقه‌بندی پیام (watchlist / analysis / pump_signal / pump_report / irrelevant / ...)
    "summary"           # خلاصه‌ای از محتوا یا عملیات (حداکثر ~200 کاراکتر)
]

# -------------------------------
# ابزارهای کمکی
# -------------------------------

def _ensure_dir_exists(path: str) -> None:
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)

def ensure_log_file_exists() -> None:
    """
    بررسی و ایجاد فایل لاگ با هدر در صورت عدم وجود.
    """
    _ensure_dir_exists(LOG_PATH)
    if not os.path.exists(LOG_PATH):
        with open(LOG_PATH, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()

def _now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def _sanitize_summary(text: str, max_len: int = 200) -> str:
    """
    حذف سطر جدید/تب/کاراکترهای کنترلی و کوتاه‌سازی امن.
    """
    if text is None:
        return ""
    # نرمال‌سازی یونیکد
    text = unicodedata.normalize("NFC", str(text))
    # حذف شکست خط و تب
    text = text.replace("\r", " ").replace("\n", " ").replace("\t", " ")
    # حذف کاراکترهای کنترلی نامرئی
    text = "".join(ch for ch in text if ch.isprintable())
    # کوتاه‌سازی
    if len(text) > max_len:
        text = text[: max_len - 1] + "…"
    return text

def _safe_int(value: Optional[int]) -> Optional[int]:
    try:
        # بعضی وقت‌ها message_id به‌صورت str می‌آید
        return int(value) if value is not None and str(value).strip() != "" else None
    except Exception:
        return None

# -------------------------------
# قفل فایل (برای نوشتن همزمان)
# -------------------------------
class _FileLock:
    """
    قفل ساده بر پایه fcntl فقط برای سیستم‌های شبه‌لینوکسی.
    در ویندوز، به‌صورت بی‌صدا بدون قفل کار می‌کند.
    """
    def __init__(self, fileobj):
        self.fileobj = fileobj

    def __enter__(self):
        try:
            import fcntl  # نوع سیستم: لینوکس/یونیکس
            fcntl.flock(self.fileobj.fileno(), fcntl.LOCK_EX)
        except Exception:
            # روی سیستم‌های فاقد fcntl، بدون قفل ادامه می‌دهیم
            pass
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            import fcntl
            fcntl.flock(self.fileobj.fileno(), fcntl.LOCK_UN)
        except Exception:
            pass

# -------------------------------
# API اصلی
# -------------------------------

def register_log(message_id: Optional[int],
                 event_type: str,
                 classification: str,
                 summary: str = "") -> None:
    """
    ثبت یک خط لاگ در فایل CSV.

    Args:
        message_id (int|None): شناسه پیام (می‌تواند None باشد)
        event_type (str): نوع عملیات انجام‌شده (مثلاً: "new", "edited", "watchlist_saved", ...)
        classification (str): نوع/دسته‌بندی پیام (مثلاً: "watchlist", "analysis", "pump_signal", "pump_report", "irrelevant")
        summary (str): توضیح کوتاه (حداکثر ~200 کاراکتر)

    رفتار:
        - در صورت عدم وجود فایل، هدر ساخته می‌شود.
        - متن خلاصه پاکسازی و کوتاه می‌شود.
        - نوشتن با قفل فایل انجام می‌گیرد.
    """
    ensure_log_file_exists()

    row = {
        "timestamp": _now_utc_iso(),
        "message_id": _safe_int(message_id),
        "event_type": (event_type or "").strip(),
        "classification": (classification or "").strip(),
        "summary": _sanitize_summary(summary),
    }

    # نوشتن امن با قفل
    with open(LOG_PATH, mode="a", encoding="utf-8", newline="") as f:
        with _FileLock(f):
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writerow(row)

    # پیام کنسول مختصر (برای دیباگ فوری)
    print(f"📝 لاگ ثبت شد: {row['event_type']} / {row['classification']} / msg_id={row['message_id']}")

# -------------------------------
# هِلپرهای پرتکرار
# -------------------------------

def log_watchlist_saved(message_id: Optional[int],
                        tokens_count: int,
                        wl_date: str) -> None:
    """
    ثبت لاگ ذخیرهٔ واچ‌لیست (سازگار با لاگ‌های فعلی).
    summary نمونه: "24 tokens | 2025-08-07"
    """
    summary = f"{tokens_count} tokens | {wl_date}"
    register_log(message_id=message_id,
                 event_type="watchlist_saved",
                 classification="watchlist",
                 summary=summary)

def log_error(message_id: Optional[int],
              where: str,
              err: Exception) -> None:
    """
    ثبت خطا با خلاصهٔ فشرده.
    """
    summary = f"{where}: {type(err).__name__}: {err}"
    register_log(message_id=message_id,
                 event_type="error",
                 classification="system",
                 summary=summary)

def log_state_updated(message_id: Optional[int], summary: str = "") -> None:
    register_log(message_id=message_id,
                 event_type="state_updated",
                 classification="system",
                 summary=summary or "db_state updated")

def log_raw_saved(message_id: Optional[int]) -> None:
    register_log(message_id=message_id,
                 event_type="raw_saved",
                 classification="ingest",
                 summary="raw message stored")

# -------------------------------
# اجرای مستقیم (تست سریع)
# -------------------------------
if __name__ == "__main__":
    # نمونه تست دستی: python core/log_register.py test
    try:
        msg_id = 12345
        log_watchlist_saved(msg_id, tokens_count=25, wl_date="2025-08-07")
        register_log(msg_id, "edited", "watchlist", "پین‌شده به‌روزرسانی شد")
        log_state_updated(msg_id)
        print(f"✅ log file: {os.path.abspath(LOG_PATH)}")
    except Exception as e:
        print("❌ self-test failed:", e, file=sys.stderr)
        sys.exit(1)
