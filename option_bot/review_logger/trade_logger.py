# option_bot/logs/trade_logger.py
# TRADE FORMAT — LOCKED STANDARD
# Jai Jagannath 🙏

import json
from datetime import datetime
import pytz
import os

IST = pytz.timezone("Asia/Kolkata")

TRADE_LOG = "option_bot/logs/trades.jsonl"


# -------------------------------------------------
# Ensure log folder exists
# -------------------------------------------------
def _ensure_folder():

    folder = os.path.dirname(TRADE_LOG)

    if not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)


# -------------------------------------------------
# Timestamp
# -------------------------------------------------
def now_ts():
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")


# -------------------------------------------------
# Main trade logger
# -------------------------------------------------
def log_trade(trade=None, **kwargs):
    """
    Supports both formats:

    1️⃣ Dict format (preferred)

    log_trade({
        "engine": "...",
        "symbol": "...",
        "premium_pnl": 12
    })

    2️⃣ Keyword format (legacy)

    log_trade(
        engine="BIG_PLAYER",
        symbol="NIFTY...",
        premium_pnl=12
    )
    """

    try:

        _ensure_folder()

        # If kwargs used → convert to dict
        if trade is None:
            trade = kwargs

        # Safety fallback
        if not isinstance(trade, dict):
            trade = {"data": str(trade)}

        trade["_logged_at"] = now_ts()

        with open(TRADE_LOG, "a") as f:
            f.write(json.dumps(trade) + "\n")

    except Exception as e:

        print("[TRADE LOGGER ERROR]", e)
