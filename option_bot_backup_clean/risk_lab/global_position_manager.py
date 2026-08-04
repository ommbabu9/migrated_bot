# 🛡️ GLOBAL POSITION MANAGER — FINAL FIXED

import time
from datetime import datetime

from option_bot.runtime import shared_state
from option_bot.utils.trade_logger import log_trade
from option_bot.runtime.trade_limiter import record_trade


class GlobalPositionManager:

    def __init__(self, logger, executor):
        self.log = logger
        self.executor = executor
        self.position = None
        self.engine_callbacks = {}

    def register_engine_callback(self, engine, fn):
        self.engine_callbacks[engine] = fn

    def has_position(self):
        return self.position is not None

    def register(self, position):

        if self.position:
            return False

        position["max_profit"] = 0
        self.position = position
        self.last_entry_time = time.time()

        self.log("PM", f"🟢 ENTRY {position['engine']}")
        return True

    def on_price(self, _):

        if not self.position:
            return

        ltp = self.executor.ltp(self.position["symbol"])
        if ltp is None:
            return

        move = ltp - self.position["entry"]
        flow = shared_state.latest_flow

        if move <= -2:
            self._exit(ltp, "SL_HARD")
            return

        if move > self.position["max_profit"]:
            self.position["max_profit"] = move

        max_profit = self.position["max_profit"]

        if time.time() - self.last_entry_time < 8:
            return

        if time.time() - self.last_entry_time > 300:
            self._exit(ltp, "TIME_EXIT")
            return

        if self.position["side"] == "CE" and flow < -8:
            self._exit(ltp, "FLOW_REVERSAL")
            return

        if self.position["side"] == "PE" and flow > 8:
            self._exit(ltp, "FLOW_REVERSAL")
            return

        if self.position["side"] == "CE" and flow > 15 and move > 2:
            return

        if self.position["side"] == "PE" and flow < -15 and move > 2:
            return

        if move >= 6:
            self._exit(ltp, "BIG_TARGET")
            return

        if max_profit >= 4:
            trail = 2
        elif max_profit >= 2:
            trail = 1
        elif max_profit >= 1:
            trail = 0.5
        else:
            trail = -999

        if move <= trail:
            self._exit(ltp, "TRAIL")
            return

    def _exit(self, price, reason):

        pos = self.position

        self.executor.exit(
            trade_id=pos["trade_id"],
            symbol=pos["symbol"],
            side="SELL",
            qty=1,
            exit_price=price,
            reason=reason
        )

        pnl = price - pos["entry"]

        if pos["engine"] in self.engine_callbacks:
            self.engine_callbacks[pos["engine"]](pnl)

        self.log("EXIT", f"{pos['engine']} {reason} PNL={round(pnl,2)}")

        self.log(
            "TRADE",
            f"EXIT | pnl={round(pnl,2)} | flow={shared_state.latest_flow} | reason={reason}"
        )

        log_trade({
            "time": datetime.now().strftime("%H:%M:%S"),
            "symbol": pos["symbol"],
            "side": pos["side"],
            "entry": pos["entry"],
            "exit": price,
            "pnl": round(pnl, 2),
            "reason": reason,
            "flow": shared_state.latest_flow
        })

        record_trade(pnl)

        self.position = None
