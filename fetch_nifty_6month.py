# fetch_nifty_6month.py
# Zerodha Kite — 6 Month NIFTY 1m Data Fetch
# BACKTEST / RESEARCH ONLY
# Jai Jagannath 🙏

import os
import time
import pandas as pd
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

from option_bot.token_manager import get_kite

# ================= CONFIG =================
SYMBOL = "NIFTY 50"
EXCHANGE = "NSE"
INTERVAL = "minute"

SAVE_DIR = "option_bot/data/backtest/nifty_1m"
OUTPUT_FILE = "nifty_1m_6months.csv"

MONTHS_BACK = 6
RATE_LIMIT_SLEEP = 1.2  # Zerodha safe

# ================= UTIL =================
def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def get_instrument_token(kite):
    instruments = kite.instruments(EXCHANGE)
    for inst in instruments:
        if inst["tradingsymbol"] == SYMBOL:
            return inst["instrument_token"]
    raise Exception("❌ NIFTY instrument not found")


# ================= MAIN =================
def fetch_6_month_data():

    ensure_dir(SAVE_DIR)

    kite = get_kite()
    token = get_instrument_token(kite)

    print("✅ Zerodha connected")
    print("📌 NIFTY Token:", token)

    all_data = []

    end_date = datetime.now()
    start_date = end_date - relativedelta(months=MONTHS_BACK)

    current_start = start_date

    while current_start < end_date:

        current_end = min(current_start + timedelta(days=59), end_date)

        print(f"📥 Fetching {current_start.date()} → {current_end.date()}")

        candles = kite.historical_data(
            instrument_token=token,
            from_date=current_start,
            to_date=current_end,
            interval=INTERVAL
        )

        if candles:
            df = pd.DataFrame(candles)
            all_data.append(df)
            print(f"   ✔ Candles: {len(df)}")
        else:
            print("   ⚠ No data")

        current_start = current_end + timedelta(days=1)
        time.sleep(RATE_LIMIT_SLEEP)

    if not all_data:
        print("❌ No data collected")
        return

    final_df = pd.concat(all_data, ignore_index=True)

    # CLEAN
    final_df.drop_duplicates(subset=["date"], inplace=True)
    final_df.sort_values("date", inplace=True)

    final_df.rename(columns={"date": "time"}, inplace=True)

    save_path = os.path.join(SAVE_DIR, OUTPUT_FILE)
    final_df.to_csv(save_path, index=False)

    print("\n✅ DONE")
    print("📁 Saved:", save_path)
    print("🕯 Total candles:", len(final_df))


if __name__ == "__main__":
    fetch_6_month_data()
