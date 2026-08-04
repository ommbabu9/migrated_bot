# 🚀 FLOW + CANDLE COMBINED LOGGER (FINAL CORRECT)
# Jai Jagannath 🙏

import time
import csv
import sys
from datetime import datetime
import pytz

from option_bot.token_manager import get_kite

kite = get_kite()

IST = pytz.timezone("Asia/Kolkata")

SYMBOL_CE = None
SYMBOL_PE = None

CE_KEY = None
PE_KEY = None

CSV_FILE = f"option_bot/logs/combined_{datetime.now(IST).strftime('%Y-%m-%d')}.csv"

last_price = None

# 🕯️ candle
candle_open = candle_high = candle_low = None
candle_start = None

# 🌊 flow
flow_sum = 0


def save_row(row):
    try:
        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                row["time"],
                row["open"],
                row["high"],
                row["low"],
                row["close"],
                row["flow"]
            ])
    except Exception as e:
        print("CSV ERROR:", e)


print("🚀 COMBINED LOGGER STARTED\n")


while True:
    try:
        now = datetime.now(IST)

        # 🔄 OPTION SELECT
        if SYMBOL_CE is None or SYMBOL_PE is None:
            try:
                from option_bot.selection.option_selector import select_option

                ce = select_option("CE")
                pe = select_option("PE")

                SYMBOL_CE = ce["symbol"]
                SYMBOL_PE = pe["symbol"]

                CE_KEY = f"NFO:{SYMBOL_CE}"
                PE_KEY = f"NFO:{SYMBOL_PE}"

                print(f"🎯 SELECTED → CE:{SYMBOL_CE} | PE:{SYMBOL_PE}")
                print("✅ OPTION SELECTED")

                # 🔥 RESET STATE AFTER MODE SWITCH
                candle_start = None
                candle_open = candle_high = candle_low = None
                flow_sum = 0
                last_price = None

                print("🔄 LOGGER STATE RESET")

            except Exception as e:
                print(f"⚠️ OPTION SELECT FAIL: {e}")

                # safe startup wait
                SYMBOL_CE = None
                SYMBOL_PE = None
                CE_KEY = None
                PE_KEY = None

                time.sleep(2)

                # no option selected yet
                # allow nifty fallback logger
                pass

        # 🔥 FIXED LTP (single call)
        try:
            if CE_KEY and PE_KEY:
                data = kite.ltp([CE_KEY, PE_KEY])
                ce_price = data[CE_KEY]["last_price"]
                pe_price = data[PE_KEY]["last_price"]
                price = ce_price - pe_price
            else:
                print("🔍 DEBUG MODE ACTIVE")
                print("⏸ WAITING FOR OPTION DATA")

                time.sleep(2)
                continue

        except Exception as e:
            print("⏸ Waiting price...", e)
            time.sleep(1)
            continue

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

        # ⏱️ 1 MIN CANDLE
        if (now - candle_start).total_seconds() >= 60:

            t = now.strftime("%H:%M")

            # 🔥 CLEAN PRINT
            sys.stdout.write(
                f"[{t}] [CANDLE] O:{candle_open:.2f} H:{candle_high:.2f} L:{candle_low:.2f} C:{price:.2f} [FLOW] {round(flow_sum,2)}\n"
            )
            sys.stdout.flush()

            save_row({
                "time": t,
                "open": candle_open,
                "high": candle_high,
                "low": candle_low,
                "close": price,
                "flow": round(flow_sum, 2)
            })

            candle_start = now
            candle_open = candle_high = candle_low = price
            flow_sum = 0

        # 🔥 FINAL SPEED
        time.sleep(1)

    except Exception as e:
        print("ERROR:", e)
        time.sleep(1)
