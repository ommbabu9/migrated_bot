import time

class GlobalPositionManager:

    def __init__(self, logger):
        self.log = logger
        self.position = None

    def has_position(self):
        return self.position is not None

    def register(self, position):

        if self.position:
            return False

        self.position = position
        self.entry_time = time.time()

        self.log("PM", "🟢 ENTRY REGISTERED")
        return True

    def on_price(self, price):

        if not self.position:
            return

        move = price - self.position["entry"]

        # ❌ stop loss
        if move <= -2:
            self.log("EXIT", "❌ SL HIT")
            self.position = None
            return

        # ✅ target
        if move >= 3:
            self.log("EXIT", "💰 TARGET HIT")
            self.position = None
            return

        # ⏱ timeout exit
        if time.time() - self.entry_time > 60:
            self.log("EXIT", "⏳ TIME EXIT")
            self.position = None
