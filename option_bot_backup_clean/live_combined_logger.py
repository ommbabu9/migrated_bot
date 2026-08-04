# 🚀 FLOW + CANDLE COMBINED LOGGER (FINAL FIXED)
# Jai Jagannath 🙏

import time
import csv
from datetime import datetime
import pytz

from option_bot.token_manager import get_kite

kite = get_kite()

IST = pytz.timezone("Asia/Kolkata")

SYMBOL_CE = None
SYMBOL_PE = None

CSV_FILE = f"option_bot/logs/combined_{datetime.now(IST).strftime('%Y-%m-%d')}.csv"

last_price = None

# 🕯️ candle
candle_open = candle_high = candle_low = None
candle_start = None

# 🌊 flow sum
flow_sum = 0


# -----------------------------
# SAVE CSV
# -----------------------------
def save_row(row):
    file_exists = False
    try:
        with open(CSV_FILE, "r"):
            file_exists = True
    except:
        pass

    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["time", "open", "high", "low", "close", "flow"]
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(row)


print("🚀 COMBINED LOGGER STARTED\n")


# -----------------------------
# MAIN LOOP
# -----------------------------
while True:
    try:
        now = datetime.now(IST)

        # 🔄 OPTION SELECT (SAFE)
        if SYMBOL_CE is None or SYMBOL_PE is None:
            try:
                from option_bot.selection.option_selector import select_option

                ce = select_option("CE")
                pe = select_option("PE")

                SYMBOL_CE = ce["symbol"]
                SYMBOL_PE = pe["symbol"]

                print("✅ OPTION SELECTED")

            except Exception:
                print("⏸ Waiting for market open...")
                time.sleep(5)
                continue

        # 💰 PRICE FETCH (SAFE)
        try:
            ce_price = kite.ltp(SYMBOL_CE)[SYMBOL_CE]["last_price"]
            pe_price = kite.ltp(SYMBOL_PE)[SYMBOL_PE]["last_price"]
        except:
            print("⏸ Waiting price...")
            time.sleep(2)
            continue

        price = ce_price - pe_price

        # 🌊 FLOW
        if last_price is not None:
            flow = price - last_price
            flow_sum += flow
        else:
            flow = 0

        last_price = price

        # 🕯️ INIT
        if candle_start is None:
            candle_start = now
            candle_open = candle_high = candle_low = price

        candle_high = max(candle_high, price)
        candle_low = min(candle_low, price)

        # ⏱️ 1 MIN COMPLETE
        if (now - candle_start).total_seconds() >= 60:

            t = now.strftime("%H:%M")

            print(
                f"[{t}] O:{candle_open:.2f} "
                f"H:{candle_high:.2f} "
                f"L:{candle_low:.2f} "
                f"C:{price:.2f} "
                f"FLOW:{round(flow_sum,2)}"
            )

            save_row({
                "time": t,
                "open": candle_open,
                "high": candle_high,
                "low": candle_low,
                "close": price,
                "flow": round(flow_sum, 2)
            })

            # 🔄 RESET
            candle_start = now
            candle_open = candle_high = candle_low = price
            flow_sum = 0

        time.sleep(0.5)

    except Exception as e:
        print("ERROR:", e)
        time.sleep(2)
