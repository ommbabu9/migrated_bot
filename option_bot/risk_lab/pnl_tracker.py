class SpreadPnLTracker:
    def __init__(self):
        self.pnl = 0.0

    def update(self, pnl_change):
        self.pnl += pnl_change

    def total(self):
        return round(self.pnl, 2)
