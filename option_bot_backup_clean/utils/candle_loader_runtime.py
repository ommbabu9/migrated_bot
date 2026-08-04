import csv
from datetime import datetime
import pytz

IST = pytz.timezone("Asia/Kolkata")

FILE = "option_bot/logs/live_1m_candles.csv"

def load_last_candles(limit=50):

    try:
        with open(FILE, "r") as f:
            rows = list(csv.DictReader(f))
    except:
        return []

    rows = rows[-limit:]

    candles = []

    for r in rows:
        try:
            t = datetime.strptime(r["time"], "%H:%M")
            now = datetime.now(IST)

            fixed_time = now.replace(
                hour=t.hour,
                minute=t.minute,
                second=0,
                microsecond=0
            )

            candles.append({
                "time": fixed_time,
                "open": float(r["open"]),
                "high": float(r["high"]),
                "low": float(r["low"]),
                "close": float(r["close"]),
            })

        except Exception:
            continue

    return candles
