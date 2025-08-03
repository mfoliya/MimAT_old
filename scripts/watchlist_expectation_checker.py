# scripts/watchlist_expectation_checker.py

import os
from datetime import datetime
from persiantools.jdatetime import JalaliDate
from core.state_manager import mark_watchlist_missed, mark_watchlist_received

WATCHLIST_DIR = "data/watchlists/"

def get_today_jalali_filename():
    today = JalaliDate.today()
    return f"watchlist_{today.strftime('%Y-%m-%d')}.json"

def main():
    expected_file = get_today_jalali_filename()
    full_path = os.path.join(WATCHLIST_DIR, expected_file)

    if os.path.exists(full_path):
        print(f"✅ واچ‌لیست امروز دریافت شده: {expected_file}")
        mark_watchlist_received(datetime.now().strftime("%Y-%m-%d %H:%M"))
    else:
        print(f"⚠️ واچ‌لیست امروز یافت نشد: {expected_file}")
        mark_watchlist_missed()

if __name__ == "__main__":
    main()