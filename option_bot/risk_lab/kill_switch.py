class DailyLossKillSwitch:
    def __init__(self, max_loss):
        self.max_loss = abs(max_loss)
        self.active = True
        self.daily_pnl = 0.0

    def update(self, pnl_change):
        self.daily_pnl += pnl_change

        if self.daily_pnl <= -self.max_loss:
            print("🚨 DAILY LOSS LIMIT HIT — SESSION LOCKED")
            self.active = False

    def is_active(self):
        return self.active

    def reset(self):
        self.daily_pnl = 0.0
        self.active = True
