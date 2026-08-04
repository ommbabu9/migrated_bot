# option_bot/runtime/paper_watch_failed_move.py
# PAPER WATCH LOOP — FAILED MOVE (NO TRADE)
# Jai Jagannath 🙏

import time
import random
from datetime import datetime, time as dtime

from option_bot.utils.market_time import is_market_open

# -----------------------
# CONFIG
# -----------------------
OPEN_START  = dtime(9, 15)
WATCH_START = dtime(9, 45)
WATCH_END   = dtime(10, 0)

CHECK_INTERVAL = 60  # seconds
BREAK_BUFFER = 5     # points beyond OR

# -----------------------
# STATE
# -----------------------
opening_high = None
opening_low  = None
breakout_side = None

# -----------------------
# TEMP PAPER LTP (FAKE)
# -----------------------
def get_ltp(symbol="NIFTY"):
    """
    PAPER price feed
    Replace this later with broker LTP
    """
    base = 24600
    return base + random.uniform(-50, 50)

# -----------------------
# LOG
# -----------------------
def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)

# -----------------------
# MAIN LOOP
# -----------------------
def paper_watch_loop():
    global opening_high, opening_low, breakout_side

    log("🧪 PAPER WATCH LOOP STARTED — FAILED MOVE")
    log("MODE = PAPER | ONE EDGE ONLY | NO ORDERS")
    print("-" * 60)

    while True:
        log("🫀 HEARTBEAT — loop alive")

        now = datetime.now()
        t = now.time()

        if not is_market_open():
            log("⏸ Market closed — sleeping")
            time.sleep(300)
            continue

        price = get_ltp("NIFTY")

        # -------------------------------
        # 9:15–9:45 → BUILD OPENING RANGE
        # -------------------------------
        if OPEN_START <= t < WATCH_START:
            if opening_high is None:
                opening_high = opening_low = price
                log("📐 Building Opening Range started")

            opening_high = max(opening_high, price)
            opening_low  = min(opening_low, price)

            log(f"OR | High={opening_high:.1f} Low={opening_low:.1f} LTP={price:.1f}")

        # --------------------------------
        # 9:45–10:00 → FAILED MOVE WATCH
        # --------------------------------
        elif WATCH_START <= t <= WATCH_END and opening_high is not None:

            if breakout_side is None:
                if price > opening_high + BREAK_BUFFER:
                    breakout_side = "UP"
                    log(f"⚠️ BREAKOUT UP detected @ {price:.1f}")

                elif price < opening_low - BREAK_BUFFER:
                    breakout_side = "DOWN"
                    log(f"⚠️ BREAKOUT DOWN detected @ {price:.1f}")

                else:
                    log("👀 Watching breakout…")

            else:
                if breakout_side == "UP" and price < opening_high:
                    log("🔥 FAILED MOVE CONFIRMED (UP → BACK INSIDE RANGE)")
                    log("✅ EDGE PRESENT — PAPER SIGNAL ONLY")
                    break

                if breakout_side == "DOWN" and price > opening_low:
                    log("🔥 FAILED MOVE CONFIRMED (DOWN → BACK INSIDE RANGE)")
                    log("✅ EDGE PRESENT — PAPER SIGNAL ONLY")
                    break

                log("⏳ Breakout holding — no failure yet")

        else:
            log("Outside watch window")

        time.sleep(CHECK_INTERVAL)

# -----------------------
# ENTRY
# -----------------------
if __name__ == "__main__":
    paper_watch_loop()
