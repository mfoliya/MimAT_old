# test/test_extract_watchlist.py

import sys
sys.path.append(".")

from utils.extract_watchlist_structured import extract_watchlist_items

def test_watchlist_parser():
    sample_text = """
    🔍 واچ‌لیست امروز (دوشنبه 13 مرداد)

    🔗 شبکه solana
    🟢 #Ani (جزئیات)
    🟢 #TROLL (جزئیات) ❗️
    🟡 #Bucky (جزئیات)
    🔴 #IMAGINE (جزئیات) ✅150%
    🔴 #CHAD (جزئیات) ✅50%
    """

    result = extract_watchlist_items(sample_text)

    assert len(result) == 5
    assert result[0]["symbol"] == "ANI"
    assert result[1]["warning"] is True
    assert result[3]["gain_percent"] == 150
    assert result[4]["status"] == "red"

    print("✅ تست با موفقیت انجام شد.")

if __name__ == "__main__":
    test_watchlist_parser()
