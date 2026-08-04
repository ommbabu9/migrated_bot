# utils/market_time.py

from datetime import datetime, time as dtime
import pytz

IST = pytz.timezone("Asia/Kolkata")

def is_market_open():
    """
    NSE (Cash + NFO) market hours
    09:15 — 15:30 IST
    """

    now = datetime.now(IST)
    t = now.time()

    # Weekend guard
    if now.weekday() >= 5:   # Saturday=5, Sunday=6
        return False

    open_time = dtime(9, 15)
    close_time = dtime(15, 30)

    return open_time <= t <= close_time
