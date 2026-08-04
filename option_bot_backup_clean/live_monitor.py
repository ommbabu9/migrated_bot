# LIVE HEARTBEAT MONITOR
# Jai Jagannath 🙏

import time
from datetime import datetime
from option_bot.token_manager import get_kite

kite = get_kite()

SYMBOL = "NSE:NIFTY 50"

def print_status():

    try:
        data = kite.ltp(SYMBOL)
        price = data[SYMBOL]["last_price"]

        now = datetime.now().strftime("%H:%M:%S")

        print(f"[{now}] ❤️ Spot: {price}")

    except Exception as e:
        print("Error:", e)


print("🚀 LIVE HEARTBEAT STARTED\n")

while True:
    print_status()
    time.sleep(5)

