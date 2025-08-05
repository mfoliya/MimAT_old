# utils/extract_summary.py

import re

def extract_summary(text: str) -> str:
    summary = []

    # نماد
    symbol_match = re.search(r"#([A-Za-z0-9_]{2,10})", text)
    if symbol_match:
        summary.append(f"▫️ نماد: #{symbol_match.group(1).upper()}")

    # قیمت
    price_match = re.search(r"قیمت[:：]?\s*([0-9.]+)", text)
    if price_match:
        summary.append(f"🏷️ قیمت: {price_match.group(1)}")

    # شبکه
    net_match = re.search(r"شبکه[:：]?\s*([^\n]+)", text)
    if net_match:
        summary.append(f"🔗 شبکه: {net_match.group(1).strip()}")

    # نقدینگی
    liq_match = re.search(r"نقدینگی[:：]?\s*\$?([0-9.,KMB]+)", text)
    if liq_match:
        summary.append(f"💧 نقدینگی: {liq_match.group(1)}")

    # حجم روزانه
    vol_match = re.search(r"حجم روزانه[:：]?\s*\$?([0-9.,KMB]+)", text)
    if vol_match:
        summary.append(f"💰 حجم: {vol_match.group(1)}")

    # صرافی
    ex_match = re.search(r"صرافی[:：]?\s*([^\n]+)", text)
    if ex_match:
        summary.append(f"🏛️ صرافی: {ex_match.group(1).strip()}")

    # آدرس کانترکت
    contract_match = re.search(r"آدرس کانترکت[:：]?\s*([A-Za-z0-9]{25,})", text)
    if contract_match:
        summary.append("📄 Contract: ...")  # نمایش کامل در ذخیره تحلیل

    return "\n".join(summary) if summary else None
