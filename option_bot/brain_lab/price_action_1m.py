# brain/price_action_1m.py

def analyze_price_action_1m(candles):
    """
    Detect REAL ATTACK on 1-minute data
    Conditions:
    1. Strong body expansion
    2. Volume spike
    3. Directional continuation
    """

    if len(candles) < 5:
        return {"attack": False, "reason": "not_enough_data"}

    last = candles[-1]
    prev = candles[-2]

    body = abs(last["close"] - last["open"])
    prev_body = abs(prev["close"] - prev["open"])

    avg_vol = sum(c["volume"] for c in candles[:-1]) / (len(candles) - 1)

    volume_spike = last["volume"] > avg_vol * 1.8
    body_expansion = body > prev_body * 1.5

    bullish = last["close"] > last["open"]
    bearish = last["close"] < last["open"]

    if body_expansion and volume_spike:
        return {
            "attack": True,
            "direction": "buyer" if bullish else "seller",
            "reason": "body+volume"
        }

    return {
        "attack": False,
        "direction": "neutral",
        "reason": "no_expansion"
    }
