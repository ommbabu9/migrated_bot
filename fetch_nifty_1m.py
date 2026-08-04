# fetch_nifty_1m.py
# Fetch NIFTY 1-minute data using Zerodha Kite
# Jai Jagannath 🙏

from datetime import datetime, timedelta
import csv

from option_bot.token_manager import get_kite   # ✅ FIXED

OUT_PATH = "option_bot/data/backtest/nifty_1m/nifty_1m_5days.csv"


def fetch_nifty_1m(days=5):
    kite = get_kite()   # 🔥 SAME session as bot

    to_date = datetime.now()
    from_date = to_date - timedelta(days=days)

    print("📥 Fetching NIFTY 1m data...")
    data = kite.historical_data(
        instrument_token=256265,   # NIFTY 50
        from_date=from_date,
        to_date=to_date,
        interval="minute"
    )

    with open(OUT_PATH, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "open", "high", "low", "close", "volume"])

        for c in data:
            writer.writerow([
                c["date"],
                c["open"],
                c["high"],
                c["low"],
                c["close"],
                c["volume"]
            ])

    print(f"✅ SAVED: {OUT_PATH}")
    print("Candles:", len(data))


if __name__ == "__main__":
    fetch_nifty_1m()
