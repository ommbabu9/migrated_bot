# ⚙️ LABOUR ENGINE — CONTROLLED + SAFE
# Jai Jagannath 🙏

import time
from option_bot.selection.option_selector import select_option
from option_bot.runtime import shared_state   # 🔥 ADD

MAX_TRADES = 1       # 🔥 only 1 trade (no overtrading)
COOLDOWN = 40        # wait before next trade


class LabourEngine:

    def __init__(self, logger):
        self.log = logger
        self.global_pm = None
        self.last_entry_time = 0
        self.trade_count = 0
        self.loss_streak = 0

    def on_signal(self, decision):

        if not self.global_pm:
            return

        # ❌ already running trade
        if self.global_pm.has_position():
            return

        # ❌ max trades hit
        if self.trade_count >= MAX_TRADES:
            return

        # ❌ cooldown
        if time.time() - self.last_entry_time < COOLDOWN:
            return

        direction = decision.get("direction")

        if direction not in ["CE", "PE"]:
            return

        self._enter(direction, decision)   # 🔥 decision pass

    def _enter(self, direction, decision):

        try:
            opt = select_option(direction)
            symbol = opt["symbol"]
            premium = opt["premium"]

            result = self.global_pm.executor.place(
                symbol=symbol,
                side="BUY",
                qty=1,
                price=premium,
                tag=decision   # 🔥 IMPORTANT (SMART/FAST pass)
            )

            if not result:
                return

            position = {
                "symbol": symbol,
                "entry": premium,
                "trade_id": result["trade_id"],
                "sl": 5,
                "engine": "LABOUR",
                "side": direction,
                "type": decision.get("type", "UNKNOWN")   # 🔥 SAVE TYPE
            }

            if self.global_pm.register(position):
                self.trade_count += 1
                self.last_entry_time = time.time()

                self.log("LABOUR", f"🚀 ENTRY {symbol} @ {premium}")

                # 🔥 TRADE ENTRY LOG (ANALYZER PURPOSE)
                self.log("TRADE", f"ENTRY | flow={shared_state.latest_flow} | symbol={symbol}")

        except Exception as e:
            self.log("LABOUR", f"❌ ENTRY FAIL {e}")

    def update_after_exit(self, pnl):

        if pnl < 0:
            self.loss_streak += 1
        else:
            self.loss_streak = 0

        # 🛑 stop after 2 losses
        if self.loss_streak >= 2:
            self.trade_count = MAX_TRADES
            self.log("LABOUR", "🛑 STOP AFTER 2 LOSSES")
