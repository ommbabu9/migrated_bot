import time

class LabourEngine:

    def __init__(self, logger):
        self.log = logger
        self.global_pm = None
        self.last_entry_time = 0

    def on_signal(self, decision):

        # already trade running
        if self.global_pm.has_position():
            return

        # cooldown
        if time.time() - self.last_entry_time < 30:
            return

        direction = decision["direction"]

        position = {
            "symbol": "TEST",
            "entry": 100,
            "side": direction,
            "trade_id": int(time.time()),
            "engine": "LABOUR"
        }

        if self.global_pm.register(position):
            self.last_entry_time = time.time()
            self.log("ENTRY", f"🚀 {direction} ENTRY")
