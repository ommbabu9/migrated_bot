# option_bot/risk/weak_valid_guard.py
# WEAK VALID GUARD — FILTER CHOP & FAKE MOVES
# Blocks low-quality VALID trades before they hurt capital
# Jai Jagannath 🙏


def is_weak_valid(candles):
    """
    Returns True if structure is WEAK and should be BLOCKED.
    Designed for VALID trades only (not POWER).
    Works on last 5 candles window.
    """

    # ---------- BASIC SAFETY ----------
    if not candles or len(candles) < 5:
        return True   # insufficient structure → weak by default

    opens  = [c["open"] for c in candles]
    closes = [c["close"] for c in candles]
    highs  = [c["high"] for c in candles]
    lows   = [c["low"] for c in candles]

    # ---------- 1️⃣ RANGE CHECK ----------
    total_range = max(highs) - min(lows)
    if total_range < 25:
        return True   # too narrow → chop / no expansion

    # ---------- 2️⃣ BODY DOMINANCE ----------
    net_move = abs(closes[-1] - opens[0])
    body_ratio = net_move / (total_range + 1e-6)

    if body_ratio < 0.35:
        return True   # wick heavy → no intent

    # ---------- 3️⃣ DIRECTION CONSISTENCY ----------
    up_moves = sum(1 for i in range(1, len(closes)) if closes[i] > closes[i-1])
    down_moves = sum(1 for i in range(1, len(closes)) if closes[i] < closes[i-1])

    # market must show pressure in at least one direction
    if up_moves <= 1 and down_moves <= 1:
        return True   # random zig-zag → weak

    # ---------- 4️⃣ OVERLAP / CHOP ZONE ----------
    overlaps = 0
    for i in range(1, len(candles)):
        if lows[i] <= highs[i-1] and highs[i] >= lows[i-1]:
            overlaps += 1

    if overlaps >= 3:
        return True   # overlapping candles → chop zone

    # ---------- 5️⃣ FAKE BREAKOUT GUARD ----------
    # Big wick but no follow-through
    last_range = highs[-1] - lows[-1]
    last_body = abs(closes[-1] - opens[-1])

    if last_range > 20 and last_body < last_range * 0.3:
        return True   # rejection candle → fake move

    # ---------- ✅ PASSED ALL CHECKS ----------
    return False
