from datetime import datetime, timedelta
from option_bot.token_manager import get_kite

# Zerodha NIFTY 50 instrument token
NIFTY_TOKEN = 256265


def fetch_1m_candles(minutes=5):
    kite = get_kite()
    now = datetime.now()

    from_dt = now - timedelta(minutes=minutes)

    candles = kite.historical_data(
        instrument_token=NIFTY_TOKEN,
        from_date=from_dt,
        to_date=now,
        interval="minute"
    )

    # fallback if empty
    if not candles:
        from_dt = now - timedelta(minutes=minutes * 3)
        candles = kite.historical_data(
            instrument_token=NIFTY_TOKEN,
            from_date=from_dt,
            to_date=now,
            interval="minute"
        )

    return [
        {
            "time": c["date"],   # ⚠️ VERY IMPORTANT (live logic needs this)
            "open": c["open"],
            "high": c["high"],
            "low": c["low"],
            "close": c["close"],
            "volume": c["volume"],
        }
        for c in candles
    ]
