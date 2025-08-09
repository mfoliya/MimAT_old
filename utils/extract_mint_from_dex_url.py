# utils/extract_mint_from_dex_url.py
"""
📦 ماژول: extract_mint_from_dex_url
📌 وظیفه: گرفتن آدرس کانترکت (Mint Address) از لینک Dexscreener
📥 ورودی: URL مثل "https://dexscreener.com/solana/<pair_address>"
📤 خروجی: Mint Address (str) یا None
"""

import re
import requests
from bs4 import BeautifulSoup

DEX_API_BASE = "https://api.dexscreener.com/latest/dex/pairs/solana/"

def extract_pair_address(dex_url: str) -> str:
    """
    گرفتن pair_address از URL
    """
    match = re.search(r"solana/([A-Za-z0-9]+)", dex_url)
    return match.group(1) if match else None

def get_mint_from_dex_url(dex_url: str) -> str:
    """
    تلاش برای گرفتن Mint Address از Dexscreener API یا HTML
    """
    pair_address = extract_pair_address(dex_url)
    if not pair_address:
        print("❌ آدرس جفت معتبر پیدا نشد")
        return None

    # 1️⃣ تلاش از API
    try:
        api_url = DEX_API_BASE + pair_address
        r = requests.get(api_url, timeout=10)
        if r.status_code == 200:
            data = r.json()
            if "pairs" in data and len(data["pairs"]) > 0:
                mint = data["pairs"][0].get("baseToken", {}).get("address")
                if mint:
                    return mint
    except Exception as e:
        print(f"⚠️ خطا در API Dexscreener: {e}")

    # 2️⃣ تلاش از HTML (Scraping)
    try:
        r = requests.get(dex_url, timeout=10)
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, "html.parser")
            # جستجوی Mint Address در متن
            match = re.search(r'"baseToken":\s*\{"address":"([A-Za-z0-9]+)"', r.text)
            if match:
                return match.group(1)
    except Exception as e:
        print(f"⚠️ خطا در Scraping Dexscreener: {e}")

    print("❌ نتوانستم Mint Address را پیدا کنم")
    return None

# 📌 تست سریع
if __name__ == "__main__":
    test_url = "https://dexscreener.com/solana/3mgxf9VVDd82E75bovuAJPS1wYmJoZCAo4MB6zpQDjnv"
    mint = get_mint_from_dex_url(test_url)
    print("🔍 Mint Address:", mint)
