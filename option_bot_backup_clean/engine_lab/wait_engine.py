# option_bot/engine/wait_engine.py
# WAIT ENGINE — SAFE IDLE MODE
# 11:00–13:30 | NO TRADES | OPTIONAL HEARTBEAT
# Jai Jagannath 🙏

from datetime import datetime
import pytz

IST = pytz.timezone("Asia/Kolkata")


class WaitEngine:

    def __init__(self, logger):
        self.log = logger
        self.global_pm = None
        self.last_logged_minute = None

    # -----------------------------------------
    def reset_day(self):
        self.last_logged_minute = None

    # -----------------------------------------
    def on_candle(self, candle):
        """
        Wait engine intentionally does nothing.
        It only confirms that system is alive.
        """

        now = candle["time"]

        # Optional: log once per hour (to avoid spam)
        if self.last_logged_minute is None or now.minute == 0:
            self.log("WAIT", "⏸ WAIT MODE ACTIVE")
            self.last_logged_minute = now.minute

        return
