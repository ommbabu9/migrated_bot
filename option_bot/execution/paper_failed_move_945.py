# option_bot/execution/paper_failed_move_945.py
# PAPER TRADE — FAILED MOVE (9:45–10:00)
# RANGE 65–130 | RR 10/10
# SAFE MODE — NO REAL ORDERS
# Jai Jagannath 🙏

from datetime import datetime, time
from option_bot.data.backtest.candle_loader import load_1m_candles

CSV_PATH = "option_bot/data/backtest/nifty_1m/nifty_1m_6months.csv"

OPEN_END = time(9, 45)
CHECK_END = time(10, 0)

MIN_RANGE = 65
MAX_RANGE = 130
TARGET = 10
STOPLOSS = 10


def run():
    print("\n🧪 PAPER TRADE MODE — FAILED MOVE (SAFE)")
    print("--------------------------------------------------")

    candles = load_1m_candles(CSV_PATH)

    today = candles[-1]["time"].date()
    day_candles = [c for c in candles if c["time"].date() == today]

    if not day_candles:
        print("❌ No candles for today")
        return

    opening = [c for c in day_candles if c["time"].time() <= OPEN_END]

    high = max(c["high"] for c in opening)
    low = min(c["low"] for c in opening)
    rng = high - low

    print(f"DATE  : {today}")
    print(f"RANGE : {round(rng,1)} pts")

    if not (MIN_RANGE <= rng <= MAX_RANGE):
        print("❌ RANGE FILTER FAILED — NO TRADE")
        return

    later = [c for c in day_candles if OPEN_END < c["time"].time() <= CHECK_END]

    breakout = None
    for c in later:
        if c["high"] > high:
            breakout = "UP"
            break
        if c["low"] < low:
            breakout = "DOWN"
            break

    if not breakout:
        print("❌ No breakout — NO TRADE")
        return

    last = later[-1]["close"]

    if breakout == "UP" and last < high:
        print("🎯 FAILED UP → PAPER SELL")
        print(f"ENTRY : {last}")
        print(f"SL    : {STOPLOSS}")
        print(f"TG    : {TARGET}")
    elif breakout == "DOWN" and last > low:
        print("🎯 FAILED DOWN → PAPER BUY")
        print(f"ENTRY : {last}")
        print(f"SL    : {STOPLOSS}")
        print(f"TG    : {TARGET}")
    else:
        print("❌ Breakout held — NO TRADE")

    print("🛡️ SAFE : Paper only, no real orders")


if __name__ == "__main__":
    run()
