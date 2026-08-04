# option_bot/risk/final_safe_mode.py
# FINAL LIVE SAFE MODE
# Jai Jagannath 🙏

from option_bot.risk.opening_safe_mode import is_opening_safe_mode
from option_bot.risk.power_safe_mode import is_power_move

def should_block_trade(candles):
    """
    Returns (True, reason) if trade must be blocked.
    """

    if is_opening_safe_mode():
        return True, "OPENING_SAFE_MODE"

    if is_power_move(candles):
        return True, "POWER_SAFE_MODE"

    return False, None
