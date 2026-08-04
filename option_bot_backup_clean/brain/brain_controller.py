import time

class BrainController:

    def __init__(self, logger):
        self.log = logger
        self.last_trade_time = 0
        self.cooldown = 60

    def on_candle(self, candle, flow):

        now = time.time()

        body = candle["close"] - candle["open"]
        range_ = candle["high"] - candle["low"]

        if range_ == 0:
            return None

        strength = abs(body) / range_
        direction = "UP" if body > 0 else "DOWN"

        self.log("DEBUG", f"FLOW={round(flow,2)} DIR={direction} STR={round(strength,2)}")

        decision = None

        # 🔥 GOLD FAILED MOVE
        if direction == "UP" and flow < -5 and strength > 0.5:
            decision = {"direction": "PE"}

        elif direction == "DOWN" and flow > 5 and strength > 0.5:
            decision = {"direction": "CE"}

        # ⏱ cooldown
        if decision:
            if now - self.last_trade_time < self.cooldown:
                return None

            self.last_trade_time = now
            self.log("BRAIN", f"🎯 SIGNAL {decision['direction']}")
            return decision

        return None
