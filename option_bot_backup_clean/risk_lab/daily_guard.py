# 🔥 DAILY GUARD (PROFIT LOCK + LOSS CONTROL)
# Jai Jagannath 🙏

class DailyGuard:

    def __init__(self, logger):
        self.log = logger
        self.reset()

    # ---------------- RESET ----------------
    def reset(self):
        self.daily_pnl = 0
        self.trade_count = 0
        self.locked = False

    # ---------------- UPDATE ----------------
    def on_trade_close(self, pnl):

        self.daily_pnl += pnl
        self.trade_count += 1

        self.log("GUARD", f"PNL={round(self.daily_pnl,2)} | Trades={self.trade_count}")

        # 🔥 PROFIT LOCK
        if self.daily_pnl >= 15:
            self.locked = True
            self.log("GUARD", "🟢 PROFIT TARGET HIT → STOP")

        # 🔥 LOSS LOCK
        if self.daily_pnl <= -10:
            self.locked = True
            self.log("GUARD", "🔴 LOSS LIMIT HIT → STOP")

        # 🔥 TRADE LIMIT
        if self.trade_count >= 6:
            self.locked = True
            self.log("GUARD", "⚠️ MAX TRADES HIT → STOP")

    # ---------------- CHECK ----------------
    def can_trade(self):
        return not self.locked
