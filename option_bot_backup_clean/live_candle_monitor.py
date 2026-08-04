# LIVE 1-MIN CANDLE MONITOR
# Print + Save + Color Bars
# Jai Jagannath 🙏

import time
import csv
from datetime import datetime, timedelta
import pytz
from option_bot.token_manager import get_kite

kite = get_kite()

IST = pytz.timezone("Asia/Kolkata")

SYMBOL = "NSE:NIFTY 50"

# 🔥 AUTO DATE FILE
today = datetime.now(IST).strftime("%Y-%m-%d")
CSV_FILE = f"option_bot/logs/candles_{today}.csv"

# ANSI Colors
GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"


# -----------------------------
# SAVE CANDLE (SAFE APPEND)
# -----------------------------
def save_candle(row):
    file_exists = False

    try:
        with open(CSV_FILE, "r"):
            file_exists = True
    except:
        pass

    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["time", "open", "high", "low", "close"]
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(row)


# -----------------------------
# FETCH LAST 1-MIN CANDLE
# -----------------------------
def fetch_last_1m_candle():

    now = datetime.now(IST)
    from_time = now - timedelta(minutes=2)

    candles = kite.historical_data(
        instrument_token=256265,  # NIFTY 50 token
        from_date=from_time,
        to_date=now,
        interval="minute"
    )

    if not candles:
        return None

    return candles[-1]


print(f"🚀 LIVE 1-MIN CANDLE MONITOR STARTED ({today})\n")

last_printed_time = None


# -----------------------------
# MAIN LOOP
# -----------------------------
while True:

    try:
        candle = fetch_last_1m_candle()

        if candle is None:
            time.sleep(5)
            continue

        candle_time = candle["date"].strftime("%H:%M")

        if candle_time != last_printed_time:

            o = candle["open"]
            h = candle["high"]
            l = candle["low"]
            c = candle["close"]

            color = GREEN if c >= o else RED

            print(
                f"{color}[{candle_time}] "
                f"O:{o:.1f} H:{h:.1f} L:{l:.1f} C:{c:.1f}{RESET}"
            )

            # 🔥 SAVE WITH DATE FILE
            save_candle({
                "time": candle_time,
                "open": o,
                "high": h,
                "low": l,
                "close": c
            })

            last_printed_time = candle_time

        time.sleep(5)

    except Exception as e:
        print("Error:", e)
        time.sleep(5)
