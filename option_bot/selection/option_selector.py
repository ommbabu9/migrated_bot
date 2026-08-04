# OPTION SELECTOR — STABLE LIVE VERSION

from datetime import datetime
from option_bot.utils.spot_price import get_nifty_price
from option_bot.token_manager import get_kite
from option_bot.utils.market_time import is_market_open
from option_bot.runtime import shared_state

STRIKE_STEP = 50

# 🔥 SAFE RANGE (IMPORTANT)
MIN_PREMIUM = 20
MAX_PREMIUM = 300

INSTRUMENT_CACHE = None
CACHE_TIME = None
# Load instruments once and reuse all day
CACHE_TTL = 86400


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

    # 🔥 ONLY ATM (NO RANDOM STEP)
    strike = atm

    matches = [
        i for i in nifty_options
        if i["expiry"] == nearest_expiry
        and i["strike"] == strike
    ]

    if not matches:
        raise Exception("❌ ATM option not found")

    symbol = matches[0]["tradingsymbol"]
    tradingsymbol = f"NFO:{symbol}"

    try:

        cache = getattr(shared_state, "live_option_cache", {})

        if tradingsymbol not in cache:
            try:
                from option_bot.runtime.shared_cache.cache_io import load_cache
                cache = load_cache()
            except Exception:
                cache = {}

        if tradingsymbol not in cache:
            raise Exception(f"❌ {tradingsymbol} NOT IN LIVE CACHE")

        quote = cache[tradingsymbol]

        if isinstance(quote, dict):
            ltp = quote.get("last_price")
        else:
            ltp = quote

        if ltp is None or ltp == 0:
            raise Exception("❌ ZERO LTP")

    except Exception as e:
        raise Exception(f"❌ LTP ERROR {tradingsymbol} → {e}")

    # 🔥 FILTER
    if not (MIN_PREMIUM <= ltp <= MAX_PREMIUM):
        raise Exception(f"❌ BAD PREMIUM {ltp}")

    print(f"🎯 SELECTED → {tradingsymbol} | LTP={ltp}")

    # 🔥 DIRECT VISIBILITY LOG
    with open("option_bot/logs/paper_live.log", "a") as f:
        f.write(
            f"[SELECT] "
            f"SPOT={spot} | "
            f"SYMBOL={tradingsymbol} | "
            f"STRIKE={strike} | "
            f"LTP={ltp} | "
            f"EXPIRY={nearest_expiry}\n"        )

    return {
        "symbol": symbol,
        "strike": strike,
        "premium": ltp,
        "spot": spot,
        "expiry": nearest_expiry,
    }
