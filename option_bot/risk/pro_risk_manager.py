# ================================
# 🛑 PRO RISK MANAGER
# ================================

class ProRiskManager:
    def __init__(self, log):
        self.log = log
        self.daily_pnl = 0
        self.max_loss = -20
        self.max_profit = 40
        self.trade_count = 0
        self.max_trades = 10

    def can_trade(self):
        if self.trade_count >= self.max_trades:
            self.log("RISK", "🚫 MAX TRADES DONE")
            return False

        return True

    def on_new_trade(self):
        self.trade_count += 1

    def update_pnl(self, pnl):
        self.daily_pnl += pnl
        self.log("RISK", f"📊 DAILY PNL = {self.daily_pnl:.2f}")
