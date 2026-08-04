from datetime import datetime
import pytz

IST = pytz.timezone("Asia/Kolkata")

def should_exit():
    now = datetime.now(IST)
    return now.hour == 15 and now.minute >= 10
