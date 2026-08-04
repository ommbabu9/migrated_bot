# option_bot/risk/power_entry_guard.py
# STEP-2 FINAL FIX : POWER ENTRY FILTER (PRE + ENTRY CANDLE)
# blocks POWER ignition BEFORE entry
# LIVE + BACKTEST SAFE
# Jai Jagannath 🙏

def block_power_entry(window):
    """
    True  -> BLOCK ENTRY
    False -> ALLOW ENTRY
    """

    if window is None or len(window) < 5:
        return True

    last5 = window[-5:]
    last = last5[-1]

    ranges = []
    bodies = []
    directions = []

    for c in last5:
        r = abs(c["high"] - c["low"])
        b = abs(c["close"] - c["open"])

        ranges.append(r)
        bodies.append(b)

        if c["close"] > c["open"]:
            directions.append(1)
        elif c["close"] < c["open"]:
            directions.append(-1)
        else:
            directions.append(0)

    avg_range = sum(ranges) / 5
    avg_body = sum(bodies) / 5

    # ==================================================
    # ❌ RULE 1: ENVIRONMENT POWER (PAST)
    # ==================================================
    if avg_range >= 55:
        return True

    # ==================================================
    # ❌ RULE 2: COMPRESSION → EXPLOSION
    # ==================================================
    if ranges[0] < 20 and ranges[1] < 20 and ranges[2] < 20:
        if ranges[-1] > ranges[2] * 1.8:
            return True

    # ==================================================
    # ❌ RULE 3: STOP-HUNT STRUCTURE
    # ==================================================
    if avg_range > 40 and avg_body < avg_range * 0.3:
        return True

    # ==================================================
    # ❌ RULE 4: DIRECTIONLESS CHOP
    # ==================================================
    flips = 0
    for i in range(1, len(directions)):
        if directions[i] != directions[i - 1]:
            flips += 1

    if flips >= 3:
        return True

    # ==================================================
    # ❌ RULE 5: ENTRY CANDLE ITSELF IS POWER
    # (THIS WAS MISSING)
    # ==================================================
    entry_range = abs(last["high"] - last["low"])
    entry_body = abs(last["close"] - last["open"])

    # ignition candle
    if entry_range >= 55:
        return True

    # big wick trap
    if entry_range > 40 and entry_body < entry_range * 0.25:
        return True

    # ==================================================
    # ✅ SAFE TO ENTER
    # ==================================================
    return False
