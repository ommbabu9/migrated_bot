# option_bot/runtime/market_bias.py

def get_market_state(candles):
    """
    Simple market state detection
    candles = list of dict with 'high', 'low', 'close'
    """

    if len(candles) < 5:
        return "SIDEWAYS"

    highs = [c["high"] for c in candles[-5:]]
    lows = [c["low"] for c in candles[-5:]]

    range_size = max(highs) - min(lows)

    # 🔥 EXPLOSIVE (strong move)
    if range_size > 80:
        return "EXPLOSIVE"

    # 🔥 TRENDING (moderate move)
    elif range_size > 40:
        return "TRENDING"

    # ❌ SIDEWAYS
    else:
        return "SIDEWAYS"
