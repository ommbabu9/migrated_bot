from option_bot.structure.structure_config import MIN_SWINGS

class StructureBuilder:

    def __init__(self):
        self.swings = []

    def update(self, swing):

        if swing["confirmed"]:

            if swing["swing_high"] is not None:
                c = swing["swing_high"]

                # Duplicate HIGH avoid
                if not self.swings or self.swings[-1]["type"] != "HIGH":
                    self.swings.append({
                        "type": "HIGH",
                        "price": c["high"],
                        "time": c.get("time"),
                        "candle": c
                    })

            if swing["swing_low"] is not None:
                c = swing["swing_low"]

                # Duplicate LOW avoid
                if not self.swings or self.swings[-1]["type"] != "LOW":
                    self.swings.append({
                        "type": "LOW",
                        "price": c["low"],
                        "time": c.get("time"),
                        "candle": c
                    })

        # Keep only recent swings
        self.swings = self.swings[-20:]

        print(
            "[BUILDER] "
            f"COUNT={len(self.swings)} "
            f"LAST={[s['type'] + ':' + str(s['price']) for s in self.swings[-6:]]}"
        )

        structure = "UNKNOWN"
        trend = "RANGE"

        last_high = None
        prev_high = None
        last_low = None
        prev_low = None

        highs = [s for s in self.swings if s["type"] == "HIGH"]
        lows = [s for s in self.swings if s["type"] == "LOW"]

        # Latest confirmed swings
        if highs:
            last_high = highs[-1]["price"]

        if lows:
            last_low = lows[-1]["price"]

        # Previous confirmed swings
        if len(highs) >= 2:
            prev_high = highs[-2]["price"]

        if len(lows) >= 2:
            prev_low = lows[-2]["price"]

        # Dow Theory
        if (
            last_high is not None and
            prev_high is not None and
            last_low is not None and
            prev_low is not None
        ):

            if last_high > prev_high and last_low > prev_low:
                structure = "HH_HL"
                trend = "UP"

            elif last_high < prev_high and last_low < prev_low:
                structure = "LH_LL"
                trend = "DOWN"

        return {
            "ready": len(self.swings) >= MIN_SWINGS,
            "structure": structure,
            "trend": trend,
            "last_high": last_high,
            "last_low": last_low,
            "bos": False,
            "choch": False,
            "strength": 0,
            "swings": self.swings.copy()
        }
