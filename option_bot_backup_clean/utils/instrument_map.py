# utils/instrument_map.py

from option_bot.token_manager import get_kite

def get_nifty_token():
    kite = get_kite()
    instruments = kite.instruments("NSE")

    for i in instruments:
        if i["tradingsymbol"] == "NIFTY 50":
            return i["instrument_token"]

    raise Exception("NIFTY token not found")

