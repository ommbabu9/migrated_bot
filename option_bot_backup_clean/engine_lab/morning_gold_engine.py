from option_bot.runtime.wave_detector import get_wave_state
from option_bot.runtime.confidence_engine import get_confidence
from option_bot.runtime.market_bias import get_market_state
from option_bot.soul.soul_gate import allow_trade
import time

# option_bot/engine/morning_gold_engine.py
# MORNING GOLD ENGINE — ENTRY ONLY VERSION
# Exit handled by GlobalPositionManager
# Jai Jagannath 🙏

from datetime import time as dtime
import pytz

from option_bot.execution.executor_factory import get_executor
from option_bot.selection.option_selector import select_option

IST = pytz.timezone("Asia/Kolkata")

# ================= TIME WINDOWS =================
OPEN_START = dtime(9, 15)
OPEN_END   = dtime(9, 45)
FAIL_END   = dtime(10, 0)

# ================= LOGIC PARAMS =================
EXPANSION_PTS = 80


class MorningGoldEngine:

    def __init__(self, logger, daily_kill=None):
        self.last_entry_time = 0
        self.log = logger
        self.executor = get_executor()
        self.daily_kill = daily_kill
        self.global_pm = None
        self.reset_day()

    # -------------------------------------------------
    def reset_day(self):
        self.candles = []
        self.trade_taken = False
        self.done = False

    # -------------------------------------------------
    def on_candle(self, candle):
        # 🔥 NOISE FILTER
        if abs(candle["close"] - candle["open"]) < 2:
            return

        # 🔥 ENTRY COOLDOWN
        if time.time() - self.last_entry_time < 5:
            return

        # 🔥 POSITION CHECK
        if self.global_pm.has_position():
            return

        if self.done:
            return

        # ✅ FIXED LINE (NO GARBAGE)
        t = candle["time"].time()

        # Before session
        if t < OPEN_START:
            return

        # After failure window
        if t > FAIL_END:
            self.done = True
            return

        self.candles.append(candle)

        # Attempt entry only inside failure window
        if OPEN_END <= t <= FAIL_END:
            self._try_entry()

    # -------------------------------------------------
    def _try_entry(self):

        if self.trade_taken:
            return

        if len(self.candles) < 20:
            return

        if not self.global_pm:
            self.log("MORNING", "❌ Global PM not attached")
            return

        if self.global_pm.has_position():
            return

        open_leg = [c for c in self.candles if c["time"].time() < OPEN_END]
        fail_leg = [c for c in self.candles if OPEN_END <= c["time"].time() <= FAIL_END]

        if len(open_leg) < 20 or len(fail_leg) < 5:
            return

        o_open = open_leg[0]["open"]
        o_high = max(c["high"] for c in open_leg)
        o_low  = min(c["low"] for c in open_leg)

        open_range = o_high - o_low

        # 🔥 STRUCTURAL SL/TP
        sl_points = max(15, int(open_range * 0.35))
        target_points = int(sl_points * 1.5)

        # Range filter
        if open_range < 65 or open_range > 130:
            return

        direction = None

        # Expansion detection
        if o_high - o_open >= EXPANSION_PTS:
            direction = "CE"
        elif o_open - o_low >= EXPANSION_PTS:
            direction = "PE"
        else:
            return

        last = fail_leg[-1]["close"]

        # Failure confirmation
        if direction == "CE":
            midpoint = o_open + (o_high - o_open) * 0.5
            if last >= midpoint:
                return

        if direction == "PE":
            midpoint = o_open - (o_open - o_low) * 0.5
            if last <= midpoint:
                return

        # 🔥 SOUL CHECK
        try:
            market_state = get_market_state(self.candles)
            wave = get_wave_state(self.candles)
            confidence = get_confidence(market_state, wave)

            context = {
                "market_state": market_state,
                "wave": wave,
                "confidence": confidence
            }

            allowed, reason = allow_trade(context)

            if not allowed:
                self.log("SOUL", f"❌ Blocked: {reason}")
                return
            else:
                self.log("SOUL", f"✅ Allowed: {reason}")

        except Exception as e:
            self.log("SOUL", f"⚠️ ERROR → fallback | {e}")

        self._enter_trade(direction, sl_points, target_points)

    # -------------------------------------------------
    def _enter_trade(self, direction, sl_points, target_points):

        try:
            opt = select_option(direction)
        except Exception as e:
            self.log("MORNING", f"❌ OPTION SELECT FAIL | {e}")
            return

        symbol  = opt["symbol"]
        premium = opt["premium"]

        try:
            result = self.executor.place(
                symbol=symbol,
                side="BUY",
                qty=1,
                price=premium
            )
        except Exception as e:
            self.log("MORNING", f"❌ ORDER FAILED | {e}")
            return

        position = {
            "symbol": symbol,
            "entry": premium,
            "trade_id": result["trade_id"],
            "target": target_points,
            "sl": sl_points,
            "engine": "GOLD"
        }

        if self.global_pm.register(position):

            self.log("MORNING", f"🔥 ENTRY | {symbol} @ {premium}")

            self.trade_taken = True
            self.done = True

    def update_after_exit(self, pnl):
        pass
