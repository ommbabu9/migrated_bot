import csv
from option_bot.structure.structure_engine import StructureEngine

def log(*args, **kwargs):
    pass

engine = StructureEngine(log)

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

        state = engine.update(candle)

        print(
            f"{candle['time']} | "
            f"TREND={state['trend']} | "
            f"STRUCTURE={state['structure']} | "
            f"LIQ={state['liquidity']} | "
            f"DIR={state['liquidity_direction']}"
        )

        count += 1
        if count >= 50:
            break

print(f"\nProcessed {count} candles.")
