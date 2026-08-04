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

    print(f"[DEBUG] flow={flow} momentum={momentum} strength={round(strength,2)}")

    if momentum is None or strength < 0.4:   # 🔻 relaxed
        return None

    last = flow_history[-2]

    # 🔥 relaxed spike filter
    if abs(flow) > 50:
        return None

    # =========================
    # STEP 1 → detect setup (relaxed)
    # =========================

    if last > 1 and flow < -1:
        pending_signal = "PE"
        print("[DEBUG] PE setup detected")
        return None

    if last < -1 and flow > 1:
        pending_signal = "CE"
        print("[DEBUG] CE setup detected")
        return None

    # =========================
    # STEP 2 → confirmation entry
    # =========================

    if pending_signal == "PE" and momentum == "DOWN":
        print("[DEBUG] PE ENTRY")
        pending_signal = None
        return {"engine": "GOLD", "direction": "PE"}

    if pending_signal == "CE" and momentum == "UP":
        print("[DEBUG] CE ENTRY")
        pending_signal = None
        return {"engine": "GOLD", "direction": "CE"}

    return None
