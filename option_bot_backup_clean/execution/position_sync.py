# option_bot/execution/position_sync.py
# -------------------------------------------------
# POSITION SYNC WITH ZERODHA (BROKER ↔ BOT MEMORY)
# India Style – NIFTY Index Options
# Jai Jagannath 🙏
# -------------------------------------------------

from option_bot.token_manager import get_kite
from option_bot.risk.position_state import (
    set_runtime_position,
    get_runtime_position,
    clear_runtime_position
)
from option_bot.utils.market_time import is_market_open


# -------------------------------------------------
# Fetch live open position from Zerodha (SAFE)
# -------------------------------------------------
def fetch_open_position_from_broker():
    """
    Returns one active NIFTY option position (if any)
    SAFE: Market closed → NO API CALL
    """

    # 🔒 HARD RULE: Market closed = NO broker call
    if not is_market_open():
        return None

    try:
        kite = get_kite()  # ✅ SINGLE SOURCE OF TOKEN
        positions = kite.positions()["net"]
    except Exception as e:
        print("⚠️ Broker API error — skipping position fetch")
        print("Reason:", e)
        return None

    for p in positions:
        if (
            p.get("exchange") == "NFO"
            and p.get("tradingsymbol", "").startswith("NIFTY")
            and p.get("quantity", 0) != 0
        ):
            return {
                "symbol": p["tradingsymbol"],
                "qty": abs(p["quantity"]),
                "side": "BUY" if p["quantity"] > 0 else "SELL",
                "avg_price": p["average_price"],
                "pnl": p["pnl"]
            }

    return None


# -------------------------------------------------
# Sync broker position ↔ bot runtime memory (SAFE)
# -------------------------------------------------
def sync_position_from_broker():
    """
    Safe to call on every bot start / restart
    Will NOT crash if market closed or API down
    """

    broker_pos = fetch_open_position_from_broker()
    runtime_pos = get_runtime_position()

    # ❌ No position anywhere
    if not broker_pos and not runtime_pos:
        return None

    # 🔄 Broker has position but bot forgot (restart case)
    if broker_pos and not runtime_pos:
        print("🔄 POSITION SYNC: Restoring from broker")
        set_runtime_position(
            broker_pos["symbol"],
            broker_pos["qty"],
            broker_pos["avg_price"],
            broker_pos["side"]
        )
        return broker_pos

    # 🧹 Bot thinks position exists but broker doesn't (manual exit)
    if runtime_pos and not broker_pos:
        print("🧹 POSITION SYNC: Clearing stale runtime position")
        clear_runtime_position()
        return None

    # ✅ Both exist → nothing to do
    return broker_pos
