import time

class BrainController:

    def __init__(self, logger):
        self.log = logger
        self.last_trade_time = 0
        self.cooldown = 60  # 1 trade per minute max

    def on_candle(self, candle, flow):

        now = time.time()

        body = candle["close"] - candle["open"]
        range_ = candle["high"] - candle["low"]

        if range_ == 0:
            return None

        strength = abs(body) / range_
        direction = "UP" if body > 0 else "DOWN"

        self.log("DEBUG", f"FLOW={round(flow,2)} DIR={direction} STR={round(strength,2)}")

        # cooldown
        if now - self.last_trade_time < self.cooldown:
            return None

        decision = None

        # 🔥 GOLD FAILED MOVE
        # Buyers trapped → SELL (PE)
        if direction == "UP" and flow < -5 and strength > 0.5:
            decision = {"direction": "PE", "type": "FAILED_MOVE"}

        # Sellers trapped → BUY (CE)
        elif direction == "DOWN" and flow > 5 and strength > 0.5:
            decision = {"direction": "CE", "type": "FAILED_MOVE"}

        if decision:
            self.last_trade_time = now
            self.log("BRAIN", f"GOLD → {decision['direction']}")
            return decision

        return None
