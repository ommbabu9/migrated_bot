from datetime import datetime
import pytz

IST = pytz.timezone("Asia/Kolkata")

def is_market_open():

    now = datetime.now(IST)

    start = now.replace(hour=9, minute=15, second=0, microsecond=0)
    end   = now.replace(hour=15, minute=30, second=0, microsecond=0)

    return start <= now <= end
