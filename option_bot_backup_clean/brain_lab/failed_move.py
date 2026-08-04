# -----------------------------
# 🧠 FAILED MOVE STRICT (FINAL)
# -----------------------------

def decide_failed_move(candle, flow):

    body = candle["close"] - candle["open"]
    range_ = candle["high"] - candle["low"]

    if range_ == 0:
        return None

    strength = abs(body) / range_

    # 🔥 strong candle only
    if strength < 0.6:
        return None

    # -----------------------------
    # 🎯 FAILED MOVE LOGIC
    # -----------------------------

    # UP candle but flow DOWN → TRAP → PE
    if body > 0 and flow < -5:
        return {"direction": "PE"}

    # DOWN candle but flow UP → TRAP → CE
    if body < 0 and flow > 5:
        return {"direction": "CE"}

    return None
