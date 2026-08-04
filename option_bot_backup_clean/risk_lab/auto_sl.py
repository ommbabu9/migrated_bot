# option_bot/risk/auto_sl.py
# INDIA STYLE AUTO SL — STRUCTURE + PREMIUM + CHOP + COOLDOWN
# EXIT IS LOGGING-BOUND
# Jai Jagannath 🙏

from option_bot.risk.position_state import (
    get_runtime_position,
    mark_sl_hit,
    clear_runtime_position
)

from option_bot.risk.cooldown import start_cooldown


# -------------------------------------------------
# AUTO SL CONDITION CHECK
# -------------------------------------------------
def should_auto_sl(candles, ce_premiums, pe_premiums):
    """
    Returns True if AUTO SL conditions are met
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

    score = 0

    # 1️⃣ STRUCTURE FAIL
    if side == "BUY" and "CE" in symbol:
        if last["close"] < prev["low"]:
            score += 1

    if side == "BUY" and "PE" in symbol:
        if last["close"] > prev["high"]:
            score += 1

    # 2️⃣ PREMIUM COLLAPSE
    if "CE" in symbol and len(ce_premiums) >= 3:
        if ce_premiums[-1] < ce_premiums[-2] < ce_premiums[-3]:
            score += 1

    if "PE" in symbol and len(pe_premiums) >= 3:
        if pe_premiums[-1] < pe_premiums[-2] < pe_premiums[-3]:
            score += 1

    # 3️⃣ INDIA CHOP ZONE
    if len(candles) >= 4:
        recent = candles[-3:]
        rng = max(c["high"] for c in recent) - min(c["low"] for c in recent)
        if rng < 5:
            score += 1

    # 🔒 Minimum 2 confirmations
    return score >= 2


# -------------------------------------------------
# AUTO SL HANDLER (EXIT + COOLDOWN)
# -------------------------------------------------
def handle_auto_sl(executor, candles, ce_premiums, pe_premiums):
    """
    Executes SL using executor.exit()
    Logging is guaranteed inside executor
    """

    if not should_auto_sl(candles, ce_premiums, pe_premiums):
        return False

    pos = get_runtime_position()
    if not pos:
        return False

    print("🛑 AUTO SL HIT — EXITING POSITION")

    # 🔒 EXIT VIA EXECUTOR (LIVE / PAPER SAFE)
    executor.exit(
        trade_id=pos["trade_id"],
        symbol=pos["symbol"],
        side=pos["side"],
        qty=pos["qty"],
        reason="AUTO_SL"
    )

    mark_sl_hit()
    clear_runtime_position()

    # ⏸ COOLDOWN START
    start_cooldown()

    return True
