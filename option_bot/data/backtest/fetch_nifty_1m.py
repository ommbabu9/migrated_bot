
# option_bot/data/backtest/fetch_nifty_1m.py
# Fetch NIFTY 1-minute candles for backtest
# Jai Jagannath 🙏

from datetime import datetime, timedelta
import csv
import os

from option_bot.token_manager import get_kite

# Zerodha NIFTY 50 instrument token
NIFTY_TOKEN = 256265

def fetch_nifty_1m(days=7):
    kite = get_kite()

    end = datetime.now()
    start = end - timedelta(days=days)

    print("📥 Fetching NIFTY 1-minute candles...")

    candles = kite.historical_data(
        instrument_token=NIFTY_TOKEN,
        from_date=start,
        to_date=end,
        interval="minute"
    )

    out_dir = "option_bot/data/backtest/nifty_1m"
    os.makedirs(out_dir, exist_ok=True)

    out_file = f"{out_dir}/nifty_1m_{days}days.csv"

    with open(out_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "open", "high", "low", "close", "volume"])
        for c in candles:
            writer.writerow([
                c["date"],
                c["open"],
                c["high"],
                c["low"],
                c["close"],
                c["volume"]
            ])

    print(f"✅ Saved {len(candles)} candles to {out_file}")


if __name__ == "__main__":
    fetch_nifty_1m(days=5)
