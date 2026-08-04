# option_bot/risk/auto_profit_exit.py
# ---------------------------------------
# INDIA STYLE AUTO PROFIT EXIT
# ---------------------------------------

from option_bot.risk.position_state import get_runtime_position


def should_auto_profit_exit(candles, ce_premiums, pe_premiums):
    """
    Returns True if PROFIT should be booked
    """

    pos = get_runtime_position()
    if not pos:
        return False

    symbol = pos["symbol"]
    side = pos["side"]

    if len(candles) < 3:
        return False

    last = candles[-1]
    prev = candles[-2]

    signals = 0

    # ===============================
    # CONDITION 1 — Momentum Loss
    # ===============================
    if side == "BUY" and "CE" in symbol:
        if last["close"] < prev["close"]:
            signals += 1

    if side == "BUY" and "PE" in symbol:
        if last["close"] > prev["close"]:
            signals += 1

    # ===============================
    # CONDITION 2 — Premium Stall
    # ===============================
    if "CE" in symbol and len(ce_premiums) >= 3:
        if ce_premiums[-1] <= ce_premiums[-2]:
            signals += 1

    if "PE" in symbol and len(pe_premiums) >= 3:
        if pe_premiums[-1] <= pe_premiums[-2]:
            signals += 1

    # ===============================
    # CONDITION 3 — Sideways Trap
    # ===============================
    recent_range = max(c["high"] for c in candles[-3:]) - min(c["low"] for c in candles[-3:])
    if recent_range < 6:   # NIFTY dead zone
        signals += 1

    return signals >= 2
