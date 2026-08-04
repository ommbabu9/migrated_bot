# option_bot/utils/option_price.py

from option_bot.token_manager import get_kite

def get_option_ltp(symbol):
    kite = get_kite()
    data = kite.ltp([f"NFO:{symbol}"])
    return data[f"NFO:{symbol}"]["last_price"]
