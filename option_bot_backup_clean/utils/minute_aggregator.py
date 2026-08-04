# option_bot/utils/minute_aggregator.py
# SAFE MINUTE AGGREGATOR
# Tick → 1 Minute Candle
# Jai Jagannath 🙏

from datetime import datetime
import pytz

IST = pytz.timezone("Asia/Kolkata")


class MinuteAggregator:

    def __init__(self):

        self.current_minute = None

        self.open = None
        self.high = None
        self.low = None
        self.close = None

        # last known price (API fail protection)
        self.last_price = None


    # -------------------------------------------------
    # UPDATE WITH NEW PRICE
    # -------------------------------------------------
    def update(self, price):

        now = datetime.now(IST)

        minute = now.replace(second=0, microsecond=0)


        # ---------- API FAIL PROTECTION ----------
        if price is None:

            if self.last_price is None:
                return None

            price = self.last_price

        # remember last price
        self.last_price = price


        # ---------- FIRST TICK ----------
        if self.current_minute is None:

            self._start_new(minute, price)

            return None


        # ---------- MINUTE CHANGED ----------
        if minute != self.current_minute:

            candle = {
                "time": self.current_minute,
                "open": self.open,
                "high": self.high,
                "low": self.low,
                "close": self.close
            }

            self._start_new(minute, price)

            return candle


        # ---------- SAME MINUTE UPDATE ----------
        self.high = max(self.high, price)

        self.low = min(self.low, price)

        self.close = price

        return None


    # -------------------------------------------------
    # START NEW CANDLE
    # -------------------------------------------------
    def _start_new(self, minute, price):

        self.current_minute = minute

        self.open = price
        self.high = price
        self.low = price
        self.close = price
