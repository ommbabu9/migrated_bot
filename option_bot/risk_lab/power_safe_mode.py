# option_bot/risk/power_safe_mode.py
# POWER SAFE MODE — DISCIPLINED TREND HOLD
# Jai Jagannath 🙏

def is_power_move(candles):
    """
    POWER move definition:
    1. Same direction 2 candles
    2. Expansion candle
    3. No rejection
    """

    if len(candles) < 3:
        return False

    c1, c2, c3 = candles[-3:]

    # Candle bodies
    body2 = abs(c2["close"] - c2["open"])
    body3 = abs(c3["close"] - c3["open"])

    # Avg recent body (noise filter)
    recent = candles[-6:-1] if len(candles) >= 6 else candles[:-1]
    avg_body = sum(abs(c["close"] - c["open"]) for c in recent) / max(1, len(recent))

    # Direction check
    bullish = c2["close"] > c2["open"] and c3["close"] > c3["open"]
    bearish = c2["close"] < c2["open"] and c3["close"] < c3["open"]

    direction_ok = bullish or bearish

    # Expansion check
    expansion_ok = body3 >= 1.8 * avg_body

    # No rejection (close near extreme)
    no_reject = (
        abs(c3["high"] - c3["close"]) < body3 * 0.3 or
        abs(c3["close"] - c3["low"]) < body3 * 0.3
    )

    return direction_ok and expansion_ok and no_reject
