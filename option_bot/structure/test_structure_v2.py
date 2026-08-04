from option_bot.structure.structure_engine import StructureEngine
import csv

CSV_FILE = "option_bot/data/backtest/nifty_1m/nifty_1m_6months.csv"


def log(tag, msg):
    pass


engine = StructureEngine(log)

candles = 0
swings = 0
bos = 0
choch = 0

last_high = None
last_low = None

print("=" * 70)
print("STRUCTURE V2 OFFLINE REPLAY")
print("=" * 70)

with open(CSV_FILE, newline="") as f:

    reader = csv.DictReader(f)

    for row in reader:

        candle = {
            "time": row.get("time") or row.get("datetime"),
            "open": float(row["open"]),
            "high": float(row["high"]),
            "low": float(row["low"]),
            "close": float(row["close"]),
        }

        candles += 1

        s = engine.update(candle)

        if s["last_high"] != last_high or s["last_low"] != last_low:
            swings += 1
            last_high = s["last_high"]
            last_low = s["last_low"]

            print(
                f"[SWING] {candle['time']} "
                f"H={last_high} "
                f"L={last_low} "
                f"TREND={s['trend']} "
                f"STRUCTURE={s['structure']}"
            )

        if s["bos"]:
            bos += 1
            print(
                f"[BOS] {candle['time']} "
                f"{s['bos_direction']}"
            )

        if s["choch"]:
            choch += 1
            print(
                f"[CHOCH] {candle['time']} "
                f"{s['choch_direction']}"
            )

print()
print("=" * 70)
print("SUMMARY")
print("=" * 70)
print(f"CANDLES  : {candles}")
print(f"SWINGS   : {swings}")
print(f"BOS      : {bos}")
print(f"CHOCH    : {choch}")

if candles > 0:
    print(f"TREND    : {s['trend']}")
    print(f"STRUCTURE: {s['structure']}")

print("=" * 70)
