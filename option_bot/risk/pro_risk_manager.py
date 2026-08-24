# ================================
# PRO RISK MANAGER
# ================================

class ProRiskManager:
    def __init__(self, log):
        self.log = log

        # Account-level safety limits for the current process/session.
        # Keep these conservative until live execution is fully validated.
        self.daily_pnl = 0.0
        self.max_loss = -20.0
        self.max_profit = 40.0

        self.trade_count = 0
        self.max_trades = 10
        self.locked = False

    def can_trade(self):
        if self.locked:
            self.log("RISK", "🚫 RISK LOCK ACTIVE")
            return False

        if self.daily_pnl <= self.max_loss:
            self.locked = True
            self.log(
                "RISK",
                f"🔴 DAILY LOSS LIMIT HIT | PNL={self.daily_pnl:.2f}"
            )
            return False

        if self.daily_pnl >= self.max_profit:
            self.locked = True
            self.log(
                "RISK",
                f"🟢 DAILY PROFIT LIMIT HIT | PNL={self.daily_pnl:.2f}"
            )
            return False

        if self.trade_count >= self.max_trades:
            self.log("RISK", "🚫 MAX TRADES DONE")
            return False

        return True

    def on_new_trade(self):
        self.trade_count += 1
        self.log(
            "RISK",
            f"📈 TRADE COUNT = {self.trade_count}/{self.max_trades}"
        )

    def update_pnl(self, pnl):
        try:
            pnl = float(pnl)
        except (TypeError, ValueError):
            self.log("RISK", f"⚠️ INVALID PNL: {pnl!r}")
            return

        self.daily_pnl += pnl

        self.log(
            "RISK",
            f"📊 DAILY PNL = {self.daily_pnl:.2f}"
        )

        # Lock immediately after a closed trade crosses a limit.
        if self.daily_pnl <= self.max_loss:
            self.locked = True
            self.log(
                "RISK",
                f"🔴 LOSS LOCK | DAILY PNL={self.daily_pnl:.2f}"
            )

        elif self.daily_pnl >= self.max_profit:
            self.locked = True
            self.log(
                "RISK",
                f"🟢 PROFIT LOCK | DAILY PNL={self.daily_pnl:.2f}"
            )
