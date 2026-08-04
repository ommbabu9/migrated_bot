# utils/candle_fetch.py

from datetime import datetime, timedelta
from option_bot.token_manager import get_kite

kite = get_kite()

def fetch_candles(token, interval="15minute", lookback=10):
    """
    token: instrument token (NIFTY index token)
    interval: '1minute' or '15minute'
    lookback: number of candles
    """
    to_date = datetime.now()
    from_date = to_date - timedelta(days=1)

    data = kite.historical_data(
        token,
        from_date,
        to_date,
        interval
    )

    candles = []
    for d in data[-lookback:]:
        candles.append({
            "open": d["open"],
            "high": d["high"],
            "low": d["low"],
            "close": d["close"],
            "volume": d["volume"],
        })

    return candles
