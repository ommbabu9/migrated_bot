# option_bot/execution/paper_executor.py
# PAPER EXECUTOR — CORRECT PNL + TYPE LOGGING
# Jai Jagannath 🙏

import uuid
from option_bot.logs.execution_logger import log_open, log_close
from option_bot.logs.trade_logger import log_trade


class PaperExecutor:

    def __init__(self):
        # store entry prices + type in memory
        self._entry_data = {}

    # -------------------------------------------------
    # ENTRY
    # -------------------------------------------------
    def place(self, symbol, side, qty, price=0.0, tag=None, trade_time=None):

        trade_id = str(uuid.uuid4())
        order_id = f"PAPER-{trade_id[:8]}"

        print(f"📝 PAPER ORDER → {side} {symbol} x{qty}")

        # store entry price + type
        self._entry_data[trade_id] = {
            "price": price,
            "type": tag.get("type", "UNKNOWN")
            if isinstance(tag, dict)
            else "UNKNOWN"
        }

        log_open(
            trade_id=trade_id,
            order_id=order_id,
            symbol=symbol,
            side=side,
            qty=qty,
            price=price,
        )

        return {
            "trade_id": trade_id,
            "order_id": order_id,
            "symbol": symbol,
            "side": side,
            "qty": qty,
            "entry_price": price,
            "tag": tag
        }

    # -------------------------------------------------
    # EXIT
    # -------------------------------------------------
    def exit(
        self,
        trade_id,
        symbol=None,
        side=None,
        qty=None,
        exit_price=None,
        price=None,
        reason="PAPER_EXIT"
    ):

        # 🔒 DUPLICATE EXIT GUARD
        if trade_id not in self._entry_data:
            print(
                f"⚠️ DUPLICATE EXIT BLOCKED → "
                f"{symbol} | REASON={reason}"
            )
            return {
                "trade_id": trade_id,
                "reason": "DUPLICATE_BLOCKED"
            }

        if exit_price is None and price is not None:
            exit_price = price

        exit_order_id = f"PAPER-EXIT-{trade_id[:8]}"

        # get stored entry data
        entry_data = self._entry_data.get(trade_id)

        entry_price = entry_data["price"]
        trade_type = entry_data.get("type", "UNKNOWN")

        # calculate real pnl
        if exit_price is not None:
            pnl = exit_price - entry_price
        else:
            pnl = 0

        print(f"🧾 PAPER EXIT → {symbol} | REASON={reason}")

        log_close(
            trade_id=trade_id,
            order_id=exit_order_id,
            price=exit_price,
            reason=reason,
            pnl=pnl
        )

        # 🔥 FINAL TRADE LOG
        log_trade({
            "engine": "LABOUR",
            "symbol": symbol,
            "premium_pnl": round(pnl, 2),
            "type": trade_type
        })

        # cleanup memory
        del self._entry_data[trade_id]

        return {
            "trade_id": trade_id,
            "exit_order_id": exit_order_id,
            "exit_price": exit_price,
            "reason": reason
        }

    # -------------------------------------------------
    # LTP
    # -------------------------------------------------
    def ltp(self, symbol):

        from option_bot.runtime import shared_state

        # Replay mode: never call Zerodha
        if shared_state.__dict__.get("REPLAY_MODE", False):
            trade = getattr(shared_state, "active_trade", None)
            if trade and trade.get("replay_price") is not None:
                return float(trade["replay_price"])
            return 0.0

        from option_bot.token_manager import get_kite

        kite = get_kite()
        kite_symbol = f"NFO:{symbol}"

        data = kite.ltp([kite_symbol])

        return data[kite_symbol]["last_price"]
