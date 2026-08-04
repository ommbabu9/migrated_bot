"""
Order Block Engine V1
Observation only.
"""

class OrderBlockEngine:

    def detect(self, candles):
        if len(candles) < 3:
            return None

        prev = candles[-2]
        curr = candles[-1]

        # Bullish Order Block
        if (
            prev["close"] < prev["open"]
            and curr["close"] > prev["high"]
        ):
            return {
                "type": "BULLISH",
                "high": prev["high"],
                "low": prev["low"],
                "valid": True,
            }

        # Bearish Order Block
        if (
            prev["close"] > prev["open"]
            and curr["close"] < prev["low"]
        ):
            return {
                "type": "BEARISH",
                "high": prev["high"],
                "low": prev["low"],
                "valid": True,
            }

        return None
