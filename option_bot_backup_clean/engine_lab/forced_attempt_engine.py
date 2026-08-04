# FORCED ATTEMPT ENGINE — Reality Check (10:45–11:00)
# PAPER ONLY | ONE TRADE MAX
# Jai Jagannath 🙏

from datetime import time as dtime

from option_bot.execution.executor_factory import get_executor
from option_bot.selection.option_selector import select_option
from option_bot.utils.spot_price import get_nifty_price


START = dtime(10, 45)
END   = dtime(11, 0)

TARGET = 10   # +10 premium
SL     = 5    # -5 premium


class ForcedAttemptEngine:
    def __init__(self, logger):
        self.log = logger
        self.executor = get_executor()
        self.reset_day()

    def reset_day(self):
        self.trade_taken = False
        self.position = None
        self.done = False
        self.ref_spot = None

    def in_window(self, now):
        t = now.time()
        return START <= t <= END and not self.done

    def on_tick(self, now):
        if not self.in_window(now):
            return

        spot = get_nifty_price()

        # lock reference spot
        if self.ref_spot is None:
            self.ref_spot = spot
            self.log("FORCED", f"📍 Reference spot locked @ {spot}")
            return

        if not self.trade_taken:
            move = spot - self.ref_spot

            if abs(move) < 5:
                return  # no intent yet

            direction = "BUY" if move > 0 else "SELL"
            self._enter(direction)
        else:
            self._check_exit()

    # ---------- ENTRY ----------
    def _enter(self, direction):
        try:
            opt = select_option(direction=direction)
        except Exception as e:
            self.log("FORCED", f"❌ OPTION FAIL | {e}")
            self.done = True
            return

        symbol  = opt["symbol"]
        premium = opt["premium"]

        self.log(
            "FORCED",
            f"⚠️ FORCED ENTRY | {direction} | {symbol} | Premium={premium}"
        )

        result = self.executor.place(
            side="BUY",
            symbol=symbol,
            price=premium,
            tag="FORCED_ATTEMPT"
        )

        self.position = {
            "symbol": symbol,
            "entry": premium,
            "trade_id": result.get("trade_id"),
        }

        self.trade_taken = True

    # ---------- EXIT ----------
    def _check_exit(self):
        symbol = self.position["symbol"]
        entry  = self.position["entry"]

        ltp = self.executor.ltp(symbol)
        move = ltp - entry

        if move >= TARGET:
            self.executor.exit(
                trade_id=self.position["trade_id"],
                price=ltp,
                reason="FORCED_TP"
            )
            self.log("FORCED", f"✅ TARGET HIT | +{move:.1f}")
            self._finish()

        elif move <= -SL:
            self.executor.exit(
                trade_id=self.position["trade_id"],
                price=ltp,
                reason="FORCED_SL"
            )
            self.log("FORCED", f"❌ SL HIT | {move:.1f}")
            self._finish()

    def _finish(self):
        self.done = True
        self.position = None
        self.log("FORCED", "🏁 Forced attempt finished")
