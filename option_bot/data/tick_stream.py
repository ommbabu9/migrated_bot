# option_bot/data/tick_stream.py
# LIVE TICK STREAM (NIFTY)
# Jai Jagannath 🙏

from kiteconnect import KiteTicker
from option_bot.token_manager import get_kite
from threading import Thread

latest_ticks = []
MAX_TICKS = 500

def start_tick_stream():
    kite = get_kite()
    kws = KiteTicker(kite.api_key, kite.access_token)

    NIFTY_TOKEN = 256265  # NIFTY 50

    def on_ticks(ws, ticks):
        global latest_ticks
        latest_ticks.extend(ticks)
        latest_ticks = latest_ticks[-MAX_TICKS:]

    def on_connect(ws, response):
        ws.subscribe([NIFTY_TOKEN])
        ws.set_mode(ws.MODE_FULL, [NIFTY_TOKEN])
        print("🟢 LIVE TICK STREAM CONNECTED")

    def on_close(ws, code, reason):
        print(f"🔴 Tick stream closed: {reason}")

    kws.on_ticks = on_ticks
    kws.on_connect = on_connect
    kws.on_close = on_close

    Thread(target=kws.connect, daemon=True).start()
