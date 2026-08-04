# brain/tick_price_action.py

def analyze_ticks(ticks):
    if len(ticks) < 20:
        return {"state": "WAIT", "attack": False}

    prices = [t["price"] for t in ticks]
    volumes = [t["volume"] for t in ticks]

    price_change = prices[-1] - prices[0]
    volume_change = volumes[-1] - volumes[0]

    speed = abs(price_change) / len(prices)

    # ---- LOGIC ----
    if abs(price_change) < 2:
        return {
            "state": "FIGHT",
            "attack": False,
            "reason": "no_price_move"
        }

    if volume_change < 500:
        return {
            "state": "FAKE_MOVE",
            "attack": False,
            "reason": "low_volume"
        }

    if speed > 0.15 and volume_change > 1000:
        return {
            "state": "ATTACK",
            "attack": True,
            "direction": "buyer" if price_change > 0 else "seller"
        }

    return {
        "state": "MOVE",
        "attack": False
    }
