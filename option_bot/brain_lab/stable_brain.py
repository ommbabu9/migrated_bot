
flow_history = []
pending_signal = None

def get_momentum(candle):
    if candle["close"] > candle["open"]:
        return "UP"
    elif candle["close"] < candle["open"]:
        return "DOWN"
    return None

def candle_strength(candle):
    body = abs(candle["close"] - candle["open"])
    range_ = candle["high"] - candle["low"]
    if range_ == 0:
        return 0
    return body / range_

def decide_trade(flow, candle):
    global flow_history, pending_signal

    flow_history.append(flow)
    if len(flow_history) > 5:
        flow_history.pop(0)

    if len(flow_history) < 3:
        return None

    momentum = get_momentum(candle)
    strength = candle_strength(candle)

    if momentum is None or strength < 0.6:
        return None

    last = flow_history[-2]

    # 🔥 SPIKE FILTER
    if abs(flow) > 100:
        return None

    # =========================
    # STEP 1 → detect setup
    # =========================

    # UP FAIL → wait confirmation
    if last > 30 and flow < -10:
        pending_signal = "PE"
        return None

    # DOWN FAIL → wait confirmation
    if last < -30 and flow > 10:
        pending_signal = "CE"
        return None

    # =========================
    # STEP 2 → confirmation entry
    # =========================

    if pending_signal == "PE" and momentum == "DOWN":
        pending_signal = None
        return {"engine": "GOLD", "direction": "PE"}

    if pending_signal == "CE" and momentum == "UP":
        pending_signal = None
        return {"engine": "GOLD", "direction": "CE"}

    return None

