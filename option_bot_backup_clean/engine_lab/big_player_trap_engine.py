# option_bot/engine/big_player_trap_engine.py
# BIG PLAYER — FIXED VERSION
# Jai Jagannath 🙏

import time
from datetime import time as dtime

from option_bot.execution.executor_factory import get_executor
from option_bot.selection.option_selector import select_option
from option_bot.soul.soul_wrapper import soul_check

RANGE_START = dtime(9, 30)
RANGE_END   = dtime(10, 0)

ENTRY_START = dtime(10, 0)
ENTRY_END   = dtime(10, 45)

RR_MULTIPLIER = 2
HARD_SL_CAP = 25
DAILY_STOP = 25
MAX_CONSECUTIVE_LOSS = 2


class BigPlayerTrapEngine:

    def __init__(self, logger):
        self.last_entry_time = 0
        self.log = logger
        self.executor = get_executor()
        self.global_pm = None
        self.reset_day()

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

        self.daily_loss = 0
        self.consecutive_loss = 0
        self.engine_locked = False

    def on_candle(self, candle):

        # NOISE FILTER
        if abs(candle["close"] - candle["open"]) < 2:
            return

        # ENTRY COOLDOWN
        if time.time() - self.last_entry_time < 5:
            return

        # POSITION CHECK
        if self.global_pm.has_position():
            return

        if self.done or self.engine_locked:
            return

        t = candle["time"].time()
        self.candles.append(candle)

        # BUILD RANGE
        if RANGE_START <= t <= RANGE_END:
            highs = [c["high"] for c in self.candles if RANGE_START <= c["time"].time() <= RANGE_END]
            lows  = [c["low"] for c in self.candles if RANGE_START <= c["time"].time() <= RANGE_END]

            if highs and lows:
                self.range_high = max(highs)
                self.range_low  = min(lows)

        # LOCK RANGE
        if t > RANGE_END and not self.range_locked:
            if self.range_high and self.range_low:
                self.range_locked = True
                self.log("BIG", f"🔒 Range Locked | H:{self.range_high} L:{self.range_low}")

        # ENTRY LOGIC
        if ENTRY_START <= t <= ENTRY_END:
            self._check_sweep(candle)

        if t > ENTRY_END:
            self.done = True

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

        # UPSIDE SWEEP
        if high > self.range_high and self.sweep_side is None:
            self.sweep_side = "UP"
            self.sweep_level = self.range_high
            self.sweep_candle = candle
            self.log("BIG", "⚡ Upside Sweep")

        # DOWNSIDE SWEEP
        elif low < self.range_low and self.sweep_side is None:
            self.sweep_side = "DOWN"
            self.sweep_level = self.range_low
            self.sweep_candle = candle
            self.log("BIG", "⚡ Downside Sweep")

        # ENTRY
        if self.sweep_side == "UP" and close < self.sweep_level:
            self._enter("PE", candle)

        elif self.sweep_side == "DOWN" and close > self.sweep_level:
            self._enter("CE", candle)

    def _enter(self, direction, candle):

        allowed, reason, market_state, confidence = soul_check(self.candles)

        if not allowed:
            self.log("SOUL", f"❌ {reason}")
            return

        if self.sweep_side == "UP":
            sl_price = self.sweep_candle["high"] + 2
        else:
            sl_price = self.sweep_candle["low"] - 2

        entry_price = candle["close"]
        sl_points = abs(entry_price - sl_price)

        if sl_points <= 0 or sl_points > HARD_SL_CAP:
            return

        target = sl_points * RR_MULTIPLIER

        try:
            opt = select_option(direction)
        except Exception as e:
            self.log("BIG", f"❌ OPTION FAIL {e}")
            return

        symbol = opt["symbol"]
        premium = opt["premium"]

        try:
            result = self.executor.place(symbol=symbol, side="BUY", qty=1, price=premium)
        except Exception as e:
            self.log("BIG", f"❌ ORDER FAIL {e}")
            return

        position = {
            "symbol": symbol,
            "entry": premium,
            "trade_id": result["trade_id"],
            "target": target,
            "sl": sl_points,
            "sl_price": sl_price,
            "engine": "BIG_PLAYER"
        }

        if self.global_pm.register(position):
            self.log("BIG", f"🔥 ENTRY {symbol} @ {premium}")
            self.trade_taken = True
            self.last_entry_time = time.time()

    def update_after_exit(self, pnl):

        if pnl < 0:
            self.daily_loss += abs(pnl)
            self.consecutive_loss += 1
        else:
            self.consecutive_loss = 0

        if self.daily_loss >= DAILY_STOP:
            self.engine_locked = True
            self.log("BIG", "🛑 DAILY STOP")

        if self.consecutive_loss >= MAX_CONSECUTIVE_LOSS:
            self.engine_locked = True
            self.log("BIG", "🛑 LOSS LOCK")
