"""
Liquidity Map V1

Maintains resting liquidity pools.
Observation only.
"""

class LiquidityMap:

    def __init__(self):
        self.above = []
        self.below = []

    def reset(self):
        self.above.clear()
        self.below.clear()

    def add_above(self, level, kind, time=None):
        for item in self.above:
            if item["level"] == level and item["kind"] == kind:
                return

        self.above.append({
            "level": level,
            "kind": kind,
            "time": time,
            "taken": False,
        })

    def add_below(self, level, kind, time=None):
        for item in self.below:
            if item["level"] == level and item["kind"] == kind:
                return

        self.below.append({
            "level": level,
            "kind": kind,
            "time": time,
            "taken": False,
        })



    def register_swing(self, high=None, low=None, time=None):
        if high is not None:
            self.add_above(
                level=high,
                kind="SWING_HIGH",
                time=time,
            )

        if low is not None:
            self.add_below(
                level=low,
                kind="SWING_LOW",
                time=time,
            )



    def nearest_above(self, price):
        candidates = [
            x for x in self.above
            if (not x.get("taken", False)) and x["level"] >= price
        ]
        if not candidates:
            return None
        return min(candidates, key=lambda x: x["level"])

    def nearest_below(self, price):
        candidates = [
            x for x in self.below
            if (not x.get("taken", False)) and x["level"] <= price
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda x: x["level"])

    def snapshot(self):
        return {
            "above": self.above.copy(),
            "below": self.below.copy(),
        }
