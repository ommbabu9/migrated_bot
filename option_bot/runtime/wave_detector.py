# option_bot/runtime/wave_detector.py

def get_wave_state(candles):
    """
    Simple wave detection
    """

    if len(candles) < 5:
        return "WEAK"

    last5 = candles[-5:]

    closes = [c["close"] for c in last5]
    highs  = [c["high"] for c in last5]
    lows   = [c["low"] for c in last5]

    move = closes[-1] - closes[0]
    range_size = max(highs) - min(lows)

    if abs(move) > 40 and range_size > 60:
        return "POWER"

    if abs(move) > 15:
        return "VALID"

    return "WEAK"
