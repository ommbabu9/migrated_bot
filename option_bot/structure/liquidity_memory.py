"""
Liquidity Memory V2

Keeps confirmed liquidity sweeps alive for a few candles so the
Brain can reason like a trader instead of forgetting immediately.
"""

class LiquidityMemory:

    def __init__(self, max_events=20, ttl=5):
        self.max_events = max_events
        self.ttl = ttl
        self.events = []

    def update(self):
        for e in self.events:
            e["age"] += 1
            e["valid"] = e["age"] <= self.ttl
            e["expired"] = not e["valid"]

    def remember(self, event):
        if not event:
            return

        event = dict(event)
        event["age"] = 0
        event["valid"] = True
        event["expired"] = False

        self.events.append(event)

        if len(self.events) > self.max_events:
            self.events = self.events[-self.max_events:]

    def latest(self):
        if not self.events:
            return None
        return self.events[-1]

    def latest_valid(self):
        for e in reversed(self.events):
            if e["valid"]:
                return e
        return None

    def last_side(self, side):
        for e in reversed(self.events):
            if e["side"] == side and e["valid"]:
                return e
        return None

    def clear(self):
        self.events.clear()
