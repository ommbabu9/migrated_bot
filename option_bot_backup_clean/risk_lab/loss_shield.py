# 🛡 LOSS SHIELD SYSTEM (ANTI LOSS CONTROL)
# Jai Jagannath 🙏

class LossShield:

    def __init__(self, log):
        self.log = log
        self.loss_streak = 0
        self.cooldown = 0

    # ---------------- TRADE RESULT ----------------
    def on_trade_close(self, pnl):

        if pnl < 0:
            self.loss_streak += 1
            self.cooldown = 2
            self.log("SHIELD", f"❌ LOSS streak={self.loss_streak}")
        else:
            self.loss_streak = 0
            self.cooldown = 0
            self.log("SHIELD", "✅ RESET")

    # ---------------- CAN TRADE ----------------
    def allow_trade(self):

        # ❌ cooldown active
        if self.cooldown > 0:
            self.cooldown -= 1
            self.log("SHIELD", f"⏳ Cooldown {self.cooldown}")
            return False

        # ❌ 2 loss = STOP
        if self.loss_streak >= 2:
            self.log("SHIELD", "🛑 STOP after 2 losses")
            return False

        return True
