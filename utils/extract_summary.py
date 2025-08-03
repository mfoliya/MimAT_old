# utils/extract_summary.py
import re

def extract_summary(text: str) -> str:
    summary_lines = []

    # سطح ریسک
    risk_match = re.search(r"(🟢|🟡|🔴)\s*سطح ریسک.*", text)
    if risk_match:
        summary_lines.append(risk_match.group(0))

    # نماد (با # یا Bold یا ایتالیک)
    symbol_match = re.search(r"(#|[*_])([A-Za-z0-9]{2,20})", text)
    if symbol_match:
        summary_lines.append(f"▫️ نماد: {symbol_match.group(0)}")

    # قیمت
    price_match = re.search(r"(قیمت|🏷️ قیمت):?\s*[\d.]+", text)
    if price_match:
        summary_lines.append(price_match.group(0))

    # لینک معامله در GMGN
    if "gmgn" in text.lower():
        summary_lines.append("📊 معامله در GMGN")

    # در صورت نبود اطلاعات خاص
    if not summary_lines:
        return text.strip().splitlines()[0][:50]

    return "\n".join(summary_lines)
