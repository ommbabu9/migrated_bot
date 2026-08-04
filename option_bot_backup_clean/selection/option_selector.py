# OPTION SELECTOR — PRO CLEAN (FAST + SILENT)

from datetime import datetime
from option_bot.utils.spot_price import get_nifty_price
from option_bot.token_manager import get_kite
from option_bot.utils.market_time import is_market_open

STRIKE_STEP = 50
MIN_PREMIUM = 20
MAX_PREMIUM = 500

# 🔥 CACHE (IMPORTANT)
INSTRUMENT_CACHE = None
CACHE_TIME = None
CACHE_TTL = 300  # 5 min


def round_to_atm(price):
    return round(price / STRIKE_STEP) * STRIKE_STEP


def get_nearest_expiry(instruments):
    today = datetime.now().date()
    expiries = sorted({i["expiry"] for i in instruments if i["expiry"] >= today})
    return expiries[0] if expiries else None


def load_instruments():
    global INSTRUMENT_CACHE, CACHE_TIME

    kite = get_kite()

    now = datetime.now()

    # 🔥 cache reuse
    if INSTRUMENT_CACHE and (now - CACHE_TIME).seconds < CACHE_TTL:
        return INSTRUMENT_CACHE

    instruments = kite.instruments("NFO")
    INSTRUMENT_CACHE = instruments
    CACHE_TIME = now

    return instruments


def select_option(direction):

    if not is_market_open():
        raise Exception("⏸ Market closed")

    kite = get_kite()
    spot = get_nifty_price()
    atm = round_to_atm(spot)

    # 🔥 normalize direction
    if direction in ["CE", "CALL", "BUY"]:
        opt_type = "CE"
    elif direction in ["PE", "PUT", "SELL"]:
        opt_type = "PE"
    else:
        raise Exception(f"❌ Invalid direction: {direction}")

    instruments = load_instruments()

    nifty_options = [
        i for i in instruments
        if i["name"] == "NIFTY"
        and i["instrument_type"] == opt_type
    ]

    nearest_expiry = get_nearest_expiry(nifty_options)

    for step in [0, 1, -1, 2, -2, 3, -3]:

        strike = atm + step * STRIKE_STEP

        matches = [
            i for i in nifty_options
            if i["expiry"] == nearest_expiry
            and i["strike"] == strike
        ]

        if not matches:
            continue

        symbol = matches[0]["tradingsymbol"]
        tradingsymbol = f"NFO:{symbol}"

        try:
            data = kite.ltp(tradingsymbol)
            ltp = data[tradingsymbol]["last_price"]
        except:
            continue

        if not (MIN_PREMIUM <= ltp <= MAX_PREMIUM):
            continue

        return {
            "symbol": symbol,
            "strike": strike,
            "premium": ltp,
            "spot": spot,
            "expiry": nearest_expiry,
        }

    raise Exception("❌ No tradable option found")
