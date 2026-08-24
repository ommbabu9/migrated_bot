import time

from option_bot.selection.option_selector import select_option
from option_bot.execution.executor_factory import get_executor
from option_bot.risk_lab.position_state import set_runtime_position


class LabourEngine:

    def __init__(self, logger, risk_manager=None):

        self.log = logger
        self.global_pm = None
        self.last_entry_time = 0
        self.risk_manager = risk_manager

        self.executor = get_executor()

    def on_signal(self, decision):

        # -----------------------------
        # NO SIGNAL
        # -----------------------------
        if decision is None:
            self.log(
                "ENGINE",
                "🚫 ENTRY BLOCKED | NO_SIGNAL"
            )
            return

        # -----------------------------
        # POSITION RUNNING
        # -----------------------------
        if self.global_pm.has_position():
            self.log(
                "ENGINE",
                "🚫 ENTRY BLOCKED | POSITION_EXISTS"
            )
            return

        # -----------------------------
        # RISK LIMIT
        # -----------------------------
        if self.risk_manager:

            if not self.risk_manager.can_trade():
                self.log(
                    "ENGINE",
                    "🚫 ENTRY BLOCKED | RISK_LIMIT"
                )
                return

        # -----------------------------
        # COOLDOWN
        # -----------------------------
        cooldown_left = (
            30 -
            (time.time() - self.last_entry_time)
        )

        replay_mode = decision.get("replay_mode", False)
        early_entry = bool(decision.get("early_entry", False))

        if (
            cooldown_left > 0
            and not replay_mode
            and not early_entry
        ):
            self.log(
                "ENGINE",
                f"🚫 ENTRY BLOCKED | "
                f"COOLDOWN "
                f"{cooldown_left:.1f}s LEFT"
            )
            return

        if (
            cooldown_left > 0
            and early_entry
            and not replay_mode
        ):
            self.log(
                "EARLY_HUNTER",
                f"🎯 LABOUR RE-PROBE COOLDOWN BYPASS | "
                f"{cooldown_left:.1f}s LEFT"
            )

        direction = decision.get("direction")

        if direction is None:
            self.log("ENGINE", "❌ INVALID DIRECTION")
            return

        try:

            # ---------------------------------
            # SELECT REAL OPTION
            # ---------------------------------
            selected = decision.get("selected_option")

            if not selected:
                selected = select_option(direction)

            symbol = selected["symbol"]
            premium = selected["premium"]

            self.log(
                "ENGINE",
                f"🎯 {symbol} | PREMIUM={premium}"
            )

            # ---------------------------------
            # PAPER EXECUTION
            # ---------------------------------
            order = self.executor.place(
                symbol=symbol,
                side="BUY",
                qty=65,
                price=premium,
                tag={
                    "type": direction
                },
                trade_time=decision.get("replay_time")
            )

            # ---------------------------------
            # EXECUTION SAFETY
            # ---------------------------------
            if not order or not order.get("trade_id"):
                self.log(
                    "ENGINE",
                    "🚨 ENTRY EXECUTION FAILED — POSITION NOT REGISTERED"
                )
                return

            # ---------------------------------
            # POSITION
            # ---------------------------------
            position = {
                "direction": direction,
                "price": premium,
                "symbol": symbol,
                "trade_id": order["trade_id"],
                "side": "BUY",
                "qty": 65,

                # EARLY ENTRY FOOTPRINT
                "early_entry": bool(decision.get("early_entry", False)),
                "entry_origin": decision.get("entry_origin", "NORMAL")
            }

            # ---------------------------------
            # 🔥 PASS REAL OPTION DATA
            # TO EXIT LOGIC
            # ---------------------------------
            decision["symbol"] = symbol
            decision["premium"] = premium
            decision["trade_id"] = order["trade_id"]
            decision["spot"] = selected["spot"]
            print(
                f"[EXPIRY_DEBUG] "
                f"expiry={selected['expiry']!r} "
                f"type={type(selected['expiry'])}"
            )

            decision["expiry"] = selected["expiry"]

            if self.global_pm.register(position):

                set_runtime_position(
                    trade_id=order["trade_id"],
                    symbol=symbol,
                    side="BUY",
                    qty=65,
                    entry_price=premium
                )

                self.last_entry_time = time.time()

                if self.risk_manager:
                    self.risk_manager.on_new_trade()

                self.log(
                    "ENTRY",
                    f"🚀 {direction} ENTRY {symbol} @ {premium}"
                )
            else:
                self.log(
                    "ENGINE",
                    "🚫 ENTRY BLOCKED | "
                    "PM_REGISTER_FAIL"
                )

        except Exception as e:

            self.log("ENGINE", f"❌ ENTRY ERROR {e}")
