"""
📦 ماژول: extract_dex_links_from_watchlist.py
📌 وظیفه: استخراج لینک‌های Dexscreener از پیام واچ‌لیست
📥 ورودی: متن پیام واچ‌لیست
📤 خروجی: لیستی از دیکشنری‌ها شامل:
    {
        "symbol": "SPARK",
        "dex_url": "https://dexscreener.com/solana/3mgxf9VV..."
    }
"""

import re

def extract_dex_links_from_watchlist(text: str):
    """
    ورودی:
        text (str): متن پیام واچ‌لیست
    خروجی:
        list[dict]: لیستی از {symbol, dex_url}
    """

    if not text or not isinstance(text, str):
        return []

    # الگوی پیدا کردن: #SYMBOL (جزئیات) یا #Symbol (جزئیات)
    # و استخراج لینک از markdown-style یا لینک مستقیم
    pattern = re.compile(
        r"#(?P<symbol>[A-Za-z0-9_]+)\s*\(جزئیات\)\s*(?:\[(?:جزئیات)\]\((?P<url1>https?://[^\s)]+)\)|(?P<url2>https?://[^\s)]+))?",
        re.UNICODE
    )

    results = []
    for match in pattern.finditer(text):
        symbol = match.group("symbol")
        url = match.group("url1") or match.group("url2") or None

        if url:
            results.append({
                "symbol": symbol.strip(),
                "dex_url": url.strip()
            })

    return results


if __name__ == "__main__":
    # تست نمونه
    sample_text = """
    🔗 شبکه solana
    🟡 #SPARK (جزئیات) https://dexscreener.com/solana/3mgxf9VVDd82E75bovuAJPS1wYmJoZCAo4MB6zpQDjnv
    🟢 #House (جزئیات) [جزئیات](https://dexscreener.com/solana/Gj5t6KjTw3gWW7SrMHEi1ojCkaYHyvXwA8DkVPRgZQ3k)
    """
    links = extract_dex_links_from_watchlist(sample_text)
    for item in links:
        print(item)
