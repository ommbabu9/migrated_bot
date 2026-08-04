# 🚀 LIVE EXECUTOR — FINAL CLASS VERSION
# Jai Jagannath 🙏

from option_bot.token_manager import get_kite
from option_bot.utils.market_time import is_market_open


class LiveExecutor:

    def __init__(self):
        self.kite = get_kite()

    # ---------------- PLACE ORDER ----------------
    def place(self, symbol, side, qty, price=None):

        if not is_market_open():
            print("🔒 Market closed — order blocked")
            return None

        try:
            transaction_type = (
                self.kite.TRANSACTION_TYPE_BUY
                if side == "BUY"
                else self.kite.TRANSACTION_TYPE_SELL
            )

            order_id = self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                exchange=self.kite.EXCHANGE_NFO,
                tradingsymbol=symbol,
                transaction_type=transaction_type,
                quantity=qty,
                product=self.kite.PRODUCT_MIS,
                order_type=self.kite.ORDER_TYPE_MARKET
            )

            print(f"✅ LIVE ORDER: {symbol} {side} x{qty}")

            return {"trade_id": order_id}

        except Exception as e:
            print("❌ LIVE ORDER FAILED:", e)
            return None

    # ---------------- EXIT ----------------
    def exit(self, trade_id, symbol, side, qty, exit_price, reason):

        try:
            exit_side = "SELL" if side == "BUY" else "BUY"

            transaction_type = (
                self.kite.TRANSACTION_TYPE_BUY
                if exit_side == "BUY"
                else self.kite.TRANSACTION_TYPE_SELL
            )

            self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                exchange=self.kite.EXCHANGE_NFO,
                tradingsymbol=symbol,
                transaction_type=transaction_type,
                quantity=qty,
                product=self.kite.PRODUCT_MIS,
                order_type=self.kite.ORDER_TYPE_MARKET
            )

            print(f"🧹 EXIT LIVE: {symbol} | {reason}")

        except Exception as e:
            print("❌ EXIT FAILED:", e)

    # ---------------- LTP ----------------
    def ltp(self, symbol):

        try:
            kite_symbol = f"NFO:{symbol}"
            data = self.kite.ltp(kite_symbol)
            return data[kite_symbol]["last_price"]
        except Exception as e:
            print(f"❌ LTP FAILED {symbol}:", e)
            return None

