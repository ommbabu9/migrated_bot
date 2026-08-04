#!/usr/bin/env python3

class HybridExitEngine:
    """
    Doctor Exit Engine v2
    Prototype
    """

    def __init__(self):
        self.max_price = None
        self.min_price = None

    def reset(self):
        self.max_price = None
        self.min_price = None

    def evaluate(
        self,
        entry_price,
        current_price,
        flow,
        market_mode,
        direction,
    ):
        if self.max_price is None:
            self.max_price = current_price
            self.min_price = current_price

        self.max_price = max(self.max_price, current_price)
        self.min_price = min(self.min_price, current_price)

        pnl = current_price - entry_price
        if direction == "PE":
            pnl = current_price - entry_price

        mfe = self.max_price - entry_price
        mae = self.min_price - entry_price

        decision = {
            "exit": False,
            "reason": None,
            "mfe": round(mfe, 2),
            "mae": round(mae, 2),
        }

        # Layer 1 - Emergency SL
        if pnl <= -10:
            decision["exit"] = True
            decision["reason"] = "EMERGENCY_SL"
            return decision

        # Layer 2 - Lock profit
        if mfe >= 8 and pnl <= 2:
            decision["exit"] = True
            decision["reason"] = "PROFIT_GIVEBACK"
            return decision

        # Layer 3 - Flow reversal
        if flow <= -12 and market_mode in ("CHOP", "SIDEWAYS"):
            decision["exit"] = True
            decision["reason"] = "FLOW_REVERSAL"
            return decision

        return decision


if __name__ == "__main__":
    print("Hybrid Exit Engine Ready")
