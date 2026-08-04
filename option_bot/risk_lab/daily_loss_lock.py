# option_bot/risk/daily_loss_lock.py
# DAILY MAX LOSS LOCK — INDIA STYLE (SAFE)
# Jai Jagannath 🙏

from option_bot.execution.position_sync import fetch_open_position_from_broker
from option_bot.utils.market_time import is_market_open
from option_bot.utils.mode import get_run_mode

MAX_DAILY_LOSS = -1500   # ₹ adjust as needed


def is_daily_loss_hit(day_state: dict) -> bool:
    """
    Returns True if:
    - daily loss limit breached
    - OR bot already halted for the day
    - OR broker API unstable (safety halt)

    day_state is a mutable dict, example:
    {
        "halted": False
    }
    """

    # 🔒 Already halted → remain halted
    if day_state.get("halted", False):
        return True

    # 🔒 PAPER MODE → no real loss possible
    if get_run_mode() == "paper":
        return False

    # 🔒 Market closed → NEVER call broker
    if not is_market_open():
        return False

    try:
        pos = fetch_open_position_from_broker()
    except Exception as e:
        # ⚠️ Broker timeout / API issue → safety halt
        print("⚠️ Broker API error / timeout — BOT HALTED for safety")
        print(e)
        day_state["halted"] = True
        return True

    if not pos:
        return False

    pnl = pos.get("pnl", 0)

    if pnl <= MAX_DAILY_LOSS:
        print(f"🛑 DAILY LOSS HIT: ₹{pnl}")
        day_state["halted"] = True
        return True

    return False
