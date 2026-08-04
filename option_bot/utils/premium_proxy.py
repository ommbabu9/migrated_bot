# option_bot/utils/premium_proxy.py

def premium_proxy(candles):
    """
    Spot movement se premium dominance ka अंदाज़ा
    Safe for PAPER + LIVE (spot-based)
    """

    if len(candles) < 2:
        return "NEUTRAL"

    last = candles[-1]
    prev = candles[-2]

    move = last["close"] - prev["close"]

    if move >= 20:
        return "CE_DOMINANT"
    elif move <= -20:
        return "PE_DOMINANT"
    else:
        return "NEUTRAL"
