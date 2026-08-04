# option_bot/utils/spot_price.py
# FIXED REAL-TIME PRICE FETCH

from option_bot.token_manager import get_kite


def get_nifty_price():
    kite = get_kite()

    try:
        # 🔥 BEST WORKING SYMBOL
        data = kite.ltp("NSE:NIFTY 50")

        return data["NSE:NIFTY 50"]["last_price"]

    except Exception as e:
        print("❌ LTP ERROR:", e)
        return None
