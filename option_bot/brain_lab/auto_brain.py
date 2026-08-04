# -----------------------------
# 🧠 AUTO BRAIN (FINAL LIVE STABLE)
# -----------------------------

flow_history = []
flow_dir_history = []
candle_dir_history = []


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
    print("🔥 AUTO BRAIN RUNNING")

    global flow_history, flow_dir_history, candle_dir_history

    flow_history.append(abs(flow))
    if len(flow_history) > 20:
        flow_history.pop(0)

    if len(flow_history) < 5:
        return None

    avg = sum(flow_history) / len(flow_history)

    if abs(flow) < avg * 0.8:
        return None

    if abs(flow) > avg * 2.5:
        return None

    flow_dir_history.append("UP" if flow > 0 else "DOWN")

    if len(flow_dir_history) > 2:
        flow_dir_history.pop(0)

    if len(flow_dir_history) < 2:
        return None

    if flow_dir_history[-1] != flow_dir_history[-2]:
        return None

    momentum = get_momentum(candle)
    strength = candle_strength(candle)

    if momentum is None or strength < 0.45:
        return None

    candle_dir_history.append(momentum)

    if len(candle_dir_history) > 2:
        candle_dir_history.pop(0)

    if len(candle_dir_history) < 2:
        return None

    if candle_dir_history[-1] != candle_dir_history[-2]:
        return None

    if flow > avg * 1.35 and momentum == "UP":
        return {"engine": "AUTO", "direction": "CE"}

    if flow < -avg * 1.35 and momentum == "DOWN":
        return {"engine": "AUTO", "direction": "PE"}

    return None
