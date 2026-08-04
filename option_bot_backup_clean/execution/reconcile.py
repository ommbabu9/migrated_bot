# option_bot/execution/reconcile.py
# BROKER ↔ BOT RECONCILIATION
# Jai Jagannath 🙏

import json
from option_bot.logs.execution_logger import log_open


def reconcile_missing_trades(kite):
    """
    Backfill trades that exist in Zerodha
    but are missing in trade_log.jsonl
    """

    orders = kite.orders()

    logged_orders = set()
    try:
        with open("option_bot/logs/trade_log.jsonl") as f:
            for line in f:
                j = json.loads(line)
                if "order_id" in j:
                    logged_orders.add(j["order_id"])
    except FileNotFoundError:
        pass

    for o in orders:
        if (
            o["status"] == "COMPLETE"
            and o["transaction_type"] == "BUY"
            and o["order_id"] not in logged_orders
        ):
            # 🔄 BACKFILL OPEN TRADE
            log_open(
                trade_id=o["order_id"],
                order_id=o["order_id"],
                symbol=o["tradingsymbol"],
                side="BUY",
                qty=o["quantity"],
                price=o["average_price"]
            )
            print("🔄 BACKFILLED TRADE:", o["order_id"])
