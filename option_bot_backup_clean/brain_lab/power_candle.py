# option_bot/brain/power_candle.py
# POWER candle detection logic

def is_power_candle(candle):
    """
    Detect strong momentum candle
    Returns: (True/False, 'BULL'/'BEAR'/None)
    """

    if candle is None:
        return False, None

    o = candle["open"]
    h = candle["high"]
    l = candle["low"]
    c = candle["close"]

    body = abs(c - o)
    total = h - l

    if total == 0:
        return False, None

    body_ratio = body / total

    # Bullish POWER
    if c > o and body_ratio >= 0.65 and (h - c) <= total * 0.2:
        return True, "BULL"

    # Bearish POWER
    if c < o and body_ratio >= 0.65 and (c - l) <= total * 0.2:
        return True, "BEAR"

    return False, None
