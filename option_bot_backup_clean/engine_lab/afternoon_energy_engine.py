# option_bot/engine/afternoon_energy_engine.py
# AFTERNOON LIQUIDITY ENGINE — PRO VERSION (MULTI SWEEP + STRUCTURE)
# Jai Jagannath 🙏

from datetime import time as dtime
from option_bot.execution.executor_factory import get_executor
from option_bot.selection.option_selector import select_option

# ---------------- TIME ----------------
RANGE_START = dtime(13, 0)
RANGE_END   = dtime(13, 30)

ENTRY_START = dtime(13, 30)
ENTRY_END   = dtime(14, 45)

# ---------------- RISK ----------------
RR_MULTIPLIER = 2
HARD_SL_CAP = 25
BUFFER = 1.5


class AfternoonEnergyReleaseEngine:

    def __init__(self, logger):
        self.log = logger
        self.executor = get_executor()
        self.global_pm = None
        self.reset_day()

    # -------------------------------------------------
    def reset_day(self):
        self.candles = []

        self.range_high = None
        self.range_low = None
        self.range_locked = False

        self.sweep_side = None
        self.sweep_level = None
        self.sweep_candle = None

        self.trade_taken = False
        self.done = False

        self.log("AFTERNOON", "🔄 Reset day")

    # -------------------------------------------------
    def on_candle(self, candle):

        if self.done:
            return

        t = candle["time"].time()
        self.candles.append(candle)

        # RANGE BUILD
        if RANGE_START <= t <= RANGE_END:
            highs = [c["high"] for c in self.candles if RANGE_START <= c["time"].time() <= RANGE_END]
            lows  = [c["low"] for c in self.candles if RANGE_START <= c["time"].time() <= RANGE_END]

            if highs and lows:
                self.range_high = max(highs)
                self.range_low  = min(lows)

        # RANGE LOCK
        if t > RANGE_END and not self.range_locked:
            if self.range_high is not None and self.range_low is not None:
                self.range_locked = True
                self.log("AFTERNOON", f"🔒 Range Locked | H:{self.range_high} L:{self.range_low}")

        # ENTRY WINDOW
        if ENTRY_START <= t <= ENTRY_END:
            self._check_sweep(candle)

        if t > ENTRY_END:
            self.done = True

    # -------------------------------------------------
    def _check_sweep(self, candle):

        if not self.range_locked:
            return

        if self.trade_taken:
            return

        if not self.global_pm:
            return

        if self.global_pm.has_position():
            return

        high = candle["high"]
        low  = candle["low"]
        close = candle["close"]

        # 🔥 MULTI SWEEP DETECT (IMPORTANT FIX)
        if high > self.range_high:
            self.sweep_side = "UP"
            self.sweep_level = self.range_high
            self.sweep_candle = candle
            self.log("AFTERNOON", "⚡ Upside Sweep")

        elif low < self.range_low:
            self.sweep_side = "DOWN"
            self.sweep_level = self.range_low
            self.sweep_candle = candle
            self.log("AFTERNOON", "⚡ Downside Sweep")

        # RECLAIM ENTRY
        if self.sweep_side == "UP" and close < self.sweep_level:
            self._enter("PE", candle)

        elif self.sweep_side == "DOWN" and close > self.sweep_level:
            self._enter("CE", candle)

    # -------------------------------------------------
    def _enter(self, direction, candle):

        if self.global_pm and self.global_pm.has_position():
            return

        if not self.sweep_candle:
            return

        # STRUCTURAL SL
        if self.sweep_side == "UP":
            sl_price = self.sweep_candle["high"] + BUFFER
        else:
            sl_price = self.sweep_candle["low"] - BUFFER

        entry_price = candle["close"]
        sl_points = abs(entry_price - sl_price)

        # RISK FILTER
        if sl_points <= 0 or sl_points > HARD_SL_CAP:
            self.log("AFTERNOON", f"⛔ SL too big ({round(sl_points,2)}) — Skip")
            return

        target_points = sl_points * RR_MULTIPLIER

        # OPTION SELECT
        try:
            opt = select_option(direction)
        except Exception as e:
            self.log("AFTERNOON", f"❌ OPTION FAIL | {e}")
            return

        symbol = opt["symbol"]
        premium = opt["premium"]

        # ORDER PLACE
        try:
            result = self.executor.place(
                symbol=symbol,
                side="BUY",
                qty=1,
                price=premium
            )
        except Exception as e:
            self.log("AFTERNOON", f"❌ ORDER FAIL | {e}")
            return

        # POSITION REGISTER
        position = {
            "symbol": symbol,
            "entry": premium,
            "trade_id": result["trade_id"],
            "target": target_points,
            "sl": sl_points,
            "engine": "AFTERNOON"
        }

        if self.global_pm.register(position):
            self.log(
                "AFTERNOON",
                f"🔥 ENTRY | {symbol} @ {premium} | SL={round(sl_points,2)} | T={round(target_points,2)}"
            )
            self.trade_taken = True
