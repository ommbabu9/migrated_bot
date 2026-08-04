# option_bot/data/backtest/candle_loader.py

import csv
from datetime import datetime

def parse_dt(val: str):
    """
    Handles:
    - 2026-01-30 14:30:00
    - 2026-01-30 14:30:00+05:30
    """
    try:
        return datetime.fromisoformat(val.replace("Z", ""))
    except Exception:
        return datetime.strptime(val, "%Y-%m-%d %H:%M:%S")

def load_1m_candles(csv_path):
    candles = []

    with open(csv_path, "r") as f:
        reader = csv.DictReader(f)

        for row in reader:
            try:
                # column name flexibility
                dt_raw = (
                    row.get("datetime")
                    or row.get("date")
                    or row.get("time")
                )
                if not dt_raw:
                    raise KeyError("No datetime/time column")

                candles.append({
                    "time": parse_dt(dt_raw),
                    "open": float(row["open"]),
                    "high": float(row["high"]),
                    "low": float(row["low"]),
                    "close": float(row["close"]),
                    "volume": float(row.get("volume", 0)),
                })

            except Exception as e:
                print("❌ Candle parse error:", row, e)

    return candles
