# option_bot/risk/position_state.py
# RUNTIME POSITION STATE (SINGLE SOURCE OF TRUTH)
# trade_id aware — LIVE & PAPER SAFE
# Jai Jagannath 🙏

import json
import os
from datetime import datetime

STATE_FILE = "option_bot/risk/runtime_position.json"


# -------------------------------------------------
# INTERNAL HELPERS
# -------------------------------------------------
def _save(state):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)
        f.flush()


def _load():
    if not os.path.exists(STATE_FILE):
        return None
    with open(STATE_FILE, "r") as f:
        return json.load(f)


# -------------------------------------------------
# PUBLIC API (NEW CONTRACT)
# -------------------------------------------------
def set_runtime_position(trade_id, symbol, side, qty, entry_price=None):
    """
    Call immediately after order placement
    """
    state = {
        "trade_id": trade_id,
        "symbol": symbol,
        "side": side,
        "qty": qty,
        "entry_price": entry_price,
        "sl_hit": False,
        "created_at": datetime.now().isoformat()
    }
    _save(state)


def get_runtime_position():
    """
    Returns dict or None
    """
    return _load()


def mark_sl_hit():
    """
    Mark SL hit so bot does not re-enter blindly
    """
    state = _load()
    if not state:
        return
    state["sl_hit"] = True
    _save(state)


def clear_runtime_position():
    """
    Call after manual or auto exit
    """
    if os.path.exists(STATE_FILE):
        os.remove(STATE_FILE)
