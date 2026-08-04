# option_bot/risk/power_confirm.py
# POWER CONFIRM — NO GUESS, ONLY BEHAVIOUR
# Jai Jagannath 🙏

def is_power_confirmed(candles):
    """
    POWER confirmed only if:
    - 3 consecutive higher highs OR lower lows
    - Range expanding
    """

    if len(candles) < 4:
        return False

    c1, c2, c3, c4 = candles[-4:]

    # direction check
    higher_highs = (
        c2["high"] > c1["high"] and
        c3["high"] > c2["high"] and
        c4["high"] > c3["high"]
    )

    lower_lows = (
        c2["low"] < c1["low"] and
        c3["low"] < c2["low"] and
        c4["low"] < c3["low"]
    )

    # range expansion
    r1 = c1["high"] - c1["low"]
    r4 = c4["high"] - c4["low"]

    expanding = r4 > r1 * 1.4

    return expanding and (higher_highs or lower_lows)
