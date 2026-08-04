# option_bot/utils/live_ticks.py
# FINAL LIVE TICK SYSTEM (MODE_FULL + AUTO RECONNECT)
# Jai Jagannath 🙏

from kiteconnect import KiteTicker
from option_bot.token_manager import get_kite
import time

NIFTY_TOKEN = 256265

latest_price = None
kws = None


def get_live_price():
    return latest_price


def start_websocket(log):
    global kws

    kite = get_kite()
    kws = KiteTicker(kite.api_key, kite.access_token)

    def on_ticks(ws, ticks):
        global latest_price
        if ticks:
            tick = ticks[0]
            latest_price = tick.get("last_price") or tick.get("close")

    def on_connect(ws, response):
        log("WS", "✅ Connected")
        ws.subscribe([NIFTY_TOKEN])

        # 🔥 IMPORTANT FIX
        ws.set_mode(ws.MODE_FULL, [NIFTY_TOKEN])

    def on_close(ws, code, reason):
        log("WS", f"❌ Closed: {reason}")
        reconnect(log)

    def on_error(ws, code, reason):
        log("WS", f"❌ Error: {reason}")
        reconnect(log)

    kws.on_ticks = on_ticks
    kws.on_connect = on_connect
    kws.on_close = on_close
    kws.on_error = on_error

    kws.connect(threaded=True)


def reconnect(log):
    log("WS", "🔁 Reconnecting in 5 sec...")
    time.sleep(5)
    start_websocket(log)
