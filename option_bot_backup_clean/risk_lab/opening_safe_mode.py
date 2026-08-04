# option_bot/risk/opening_safe_mode.py
# OPENING SAFE MODE — FIRST 30 MINUTES
# Jai Jagannath 🙏

from datetime import datetime, time
import pytz

IST = pytz.timezone("Asia/Kolkata")

OPEN_START = time(9, 15)
SAFE_END   = time(9, 45)   # 30 minutes safe mode

def is_opening_safe_mode():
    now = datetime.now(IST).time()
    return OPEN_START <= now < SAFE_END
