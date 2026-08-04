# option_bot/runtime/phase_detector.py
# 🔥 INTRADAY PHASE DETECTOR
# Jai Jagannath 🙏

def detect_phase(candles):
    if len(candles) < 10:
        return "WAIT"

    recent = candles[-5:]

    highs = [c["high"] for c in recent]
    lows  = [c["low"] for c in recent]

    range_size = max(highs) - min(lows)

    # ---------------- DEAD ----------------
    if range_size < 5:
        return "DEAD"

    # ---------------- TREND ----------------
    first = recent[0]["close"]
    last  = recent[-1]["close"]

    move = last - first

    if move > 6:
        return "TREND_UP"

    if move < -6:
        return "TREND_DOWN"

    # ---------------- CHOP ----------------
    return "CHOP"
