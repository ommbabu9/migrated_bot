def should_exit_india_style(
    decision,
    entry_candle,
    current_candle,
    ce_premiums,
    pe_premiums,
    minutes_in_trade
):
    if decision == "CE":
        if current_candle["low"] < entry_candle["low"]:
            return True, "STRUCTURE_BREAK"

    if decision == "PE":
        if current_candle["high"] > entry_candle["high"]:
            return True, "STRUCTURE_BREAK"

    if decision == "CE":
        if pe_premiums[-1] > max(pe_premiums[:-1]):
            return True, "PREMIUM_AGAINST"

    if decision == "PE":
        if ce_premiums[-1] > max(ce_premiums[:-1]):
            return True, "PREMIUM_AGAINST"

    if minutes_in_trade >= 7:
        return True, "TIME_EXIT"

    return False, None
