class ProfitLock:

    def __init__(self, log):
        self.log = log
        self.entry_price = None
        self.max_profit = 0
        self.locked_price = None

    def on_entry(self, entry_price):
        self.entry_price = entry_price
        self.max_profit = 0
        self.locked_price = entry_price
        self.log("LOCK", f"Entry set @ {entry_price}")

    def update(self, current_price):

        if self.entry_price is None:
            return None

        profit = current_price - self.entry_price

        # 🔥 Track max profit
        if profit > self.max_profit:
            self.max_profit = profit

        # 🟢 LEVEL 1: Breakeven lock
        if self.max_profit > 5:
            self.locked_price = self.entry_price

        # 🟡 LEVEL 2: Trailing lock
        if self.max_profit > 10:
            self.locked_price = self.entry_price + (self.max_profit * 0.5)

        # 🔴 EXIT condition
        if current_price < self.locked_price:
            self.log("EXIT", f"Profit lock hit @ {current_price}")
            return "EXIT"

        return None

    def reset(self):
        self.entry_price = None
        self.max_profit = 0
        self.locked_price = None
