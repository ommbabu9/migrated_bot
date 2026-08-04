from option_bot.token_manager import get_kite
from option_bot.risk_lab.position_state import (
    set_runtime_position,
    get_runtime_position,
    clear_runtime_position,
)
from option_bot.utils.market_time import is_market_open


def fetch_open_position_from_broker():

    if not is_market_open():
        return None

    try:
        kite = get_kite()
        positions = kite.positions()["net"]
    except Exception as e:
        print("⚠️ Broker API error:", e)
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
            }

    return None


def sync_position_from_broker():

    broker_pos = fetch_open_position_from_broker()
    runtime_pos = get_runtime_position()

    if not broker_pos and not runtime_pos:
        return None

    if broker_pos and not runtime_pos:
        print("🔄 POSITION SYNC: Restoring from broker")

        set_runtime_position(
            trade_id="BROKER_SYNC",
            symbol=broker_pos["symbol"],
            side=broker_pos["side"],
            qty=broker_pos["qty"],
            entry_price=broker_pos["avg_price"],
        )

        return broker_pos

    if runtime_pos and not broker_pos:
        print("🧹 POSITION SYNC: Clearing stale runtime position")
        clear_runtime_position()
        return None

    return broker_pos
