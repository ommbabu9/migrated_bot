def analyze_price_action(candles):
    if len(candles) < 2:
        return {
            "state": "FIGHT",
            "pressure": "neutral",
            "attack": False,
            "range": 0
        }

    highs = [c["high"] for c in candles]
    lows  = [c["low"] for c in candles]
    closes = [c["close"] for c in candles]

    rng = max(highs) - min(lows)

    pressure = "buyer" if closes[-1] > closes[0] else "seller"
    attack = rng > 20   # attack threshold

    state = "ATTACK" if attack else "MOVE"

    return {
        "state": state,
        "pressure": pressure,
        "attack": attack,
        "range": rng
    }
