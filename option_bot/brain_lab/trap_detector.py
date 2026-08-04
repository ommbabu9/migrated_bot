class TrapDetector:

    def __init__(self, logger):
        self.log = logger
        self.candles = []
        self.current_trap = None

    def on_candle(self, candle):

        self.candles.append(candle)

        if len(self.candles) > 10:
            self.candles.pop(0)

        if len(self.candles) < 5:
            return

        highs = [c["high"] for c in self.candles]
        lows = [c["low"] for c in self.candles]

        last_high = max(highs[:-1])
        last_low = min(lows[:-1])

        close = self.candles[-1]["close"]

        self.current_trap = None

        if close < last_high and self.candles[-2]["high"] > last_high:
            self.current_trap = "TRAP_UP"
            self.log("TRAP", "UP TRAP")

        if close > last_low and self.candles[-2]["low"] < last_low:
            self.current_trap = "TRAP_DOWN"
            self.log("TRAP", "DOWN TRAP")

    def is_trap(self):
        return self.current_trap
