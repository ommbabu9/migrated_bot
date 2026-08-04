# option_bot/data/historical_loader.py
# FINAL STABLE BACKFILL (PRODUCTION READY)
# Jai Jagannath 🙏

from datetime import datetime, timedelta
import pytz
from option_bot.utils.candle_fetch import get_kite

IST = pytz.timezone("Asia/Kolkata")


def fetch_last_30_candles():

    try:
        kite = get_kite()
    except Exception:
        return []

    now = datetime.now(IST)

    # 🔥 IMPORTANT: 60 min नहीं — 2 घंटे
    from_time = now - timedelta(hours=2)

    instrument_token = 256265  # NIFTY

    try:
        candles = kite.historical_data(
            instrument_token,
            from_time,
            now,
            "minute"
        )
    except Exception:
        return []

    # ❌ No data
    if not candles:
        return []

    formatted = []

    for c in candles[-30:]:
        try:
            formatted.append({
                "time": c["date"].astimezone(IST),
                "open": float(c["open"]),
                "high": float(c["high"]),
                "low": float(c["low"]),
                "close": float(c["close"])
            })
        except Exception:
            continue

    return formatted
