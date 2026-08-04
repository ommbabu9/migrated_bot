# option_bot/risk/power_guard.py
# POWER WAVE RISK GOVERNOR
# Jai Jagannath 🙏

def power_exit_decision(
    move: float,
    candles_held: int,
    zone: str,
    max_favourable: float,
    mood_info: dict
):
    """
    Returns:
        (exit_now: bool, exit_reason: str | None)
    """

    # 🔒 GLOBAL RISK OFF → POWER NOT ALLOWED
    if not mood_info.get("allow_power", False):
        return True, "GLOBAL_RISK_OFF"

    # ⚡ FAST FAILURE: power failed early
    if candles_held <= 5 and max_favourable > 0 and move < max_favourable * 0.5:
        return True, "POWER_FAIL_FAST"

    # 🛑 HARD LOSS CAP (MOST IMPORTANT)
    if move <= -40:
        return True, "POWER_HARD_CAP"

    # ❌ NOT CONFIRMED STRUCTURE
    if zone not in ("Z2", "Z3"):
        return True, "POWER_ZONE_REJECT"

    if candles_held < 25:
        return True, "POWER_TIME_REJECT"

    # ✅ HOLD POWER (NO EXIT)
    return False, None
