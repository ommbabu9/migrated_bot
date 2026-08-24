import csv

CSV = "option_bot/data/backtest/nifty_1m/nifty_1m_5days_NEW.csv"

count = 0

with open(CSV, newline="") as f:
    reader = csv.DictReader(f)

    for row in reader:
        candle = {
            "time": row["datetime"],
            "open": float(row["open"]),
            "high": float(row["high"]),
            "low": float(row["low"]),
            "close": float(row["close"]),
        }

        print(candle)

        count += 1
        if count >= 10:
            break

print("\nTOTAL CANDLES READ:", count)
