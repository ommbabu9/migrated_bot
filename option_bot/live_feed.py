# option_bot/live_feed.py
# 🚀 FINAL LIVE FEED (STABLE + FILTERED)

from kiteconnect import KiteTicker
from option_bot.token_manager import get_kite


def start_live_feed(on_tick):

    kite = get_kite()

    api_key = kite.api_key
    access_token = kite.access_token

    # ---------------- TOKEN (NIFTY FUTURE) ----------------
    try:
        instruments = kite.instruments("NFO")

        nifty_fut = [
            i for i in instruments
            if i["name"] == "NIFTY" and i["instrument_type"] == "FUT"
        ]

        nifty_fut = sorted(nifty_fut, key=lambda x: x["expiry"])
        token = nifty_fut[0]["instrument_token"]

    except Exception as e:
        print("❌ FUTURE TOKEN ERROR:", e)
        token = 256265  # fallback (slow)

    print("🎯 USING TOKEN:", token)

    kws = KiteTicker(api_key, access_token)

    # ---------------- PRICE FILTER ----------------
    last_price = {"value": None}

    def on_ticks(ws, ticks):
        for tick in ticks:
            price = tick.get("last_price")

            if price is None:
                continue

            # 🔥 FILTER SAME PRICE
            if last_price["value"] == price:
                continue

            last_price["value"] = price

            on_tick(price)

    def on_connect(ws, response):
        print("✅ WebSocket Connected")
        ws.subscribe([token])
        ws.set_mode(ws.MODE_FULL, [token])

    def on_error(ws, code, reason):
        print("❌ WS ERROR:", reason)

    def on_close(ws, code, reason):
        print("❌ WS CLOSED:", reason)

    kws.on_ticks = on_ticks
    kws.on_connect = on_connect
    kws.on_error = on_error
    kws.on_close = on_close

    print("🚀 Starting WebSocket...")
    kws.connect(threaded=True)
