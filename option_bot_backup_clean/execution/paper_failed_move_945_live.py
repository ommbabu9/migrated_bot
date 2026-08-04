# option_bot/execution/paper_failed_move_945_live.py
# LIVE PAPER BOT — FAILED MOVE 9:45–10:00
# Jai Jagannath 🙏

import time
from datetime import datetime, time as dtime
from option_bot.data.candle_fetcher import get_live_1m_candles
from option_bot.strategy.failed_move_strict_65_130 import generate_signal

START = dtime(9, 45)
END   = dtime(10, 0)
TRADE_DONE = False

print("\n🧪 LIVE PAPER BOT — FAILED MOVE 65–130")
print("------------------------------------------------")

while True:
    now = datetime.now().time()

    if now > END or TRADE_DONE:
        print("⏹️ EXIT — SESSION CLOSED")
        break

    if now < START:
        time.sleep(20)
        continue

    candles = get_live_1m_candles()  # already returns dict with 'time'

    signal = generate_signal(candles)

    if signal:
        print(f"🔥 SIGNAL → {signal['side']} @ {candles[-1]['close']}")
        TRADE_DONE = True
    else:
        print(f"⏳ WAITING... {candles[-1]['time'].strftime('%H:%M')}")

    time.sleep(60)
