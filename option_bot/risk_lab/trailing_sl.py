class TrailingSL:
    def __init__(self, trail_amount):
        self.trail_amount = trail_amount
        self.max_profit = 0

    def check(self, pnl):
        if pnl > self.max_profit:
            self.max_profit = pnl

        # Trail hit
        if self.max_profit - pnl >= self.trail_amount:
            print("📉 TRAILING SL HIT")
            return False

        return True
