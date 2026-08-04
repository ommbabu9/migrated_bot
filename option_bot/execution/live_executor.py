# 🚀 LIVE EXECUTOR — ULTIMATE PRODUCTION VERSION
# Jai Jagannath 🙏

import time
from option_bot.token_manager import get_kite
from option_bot.utils.market_time import is_market_open
from option_bot.logs.trade_logger import log_trade
from option_bot.logs.execution_logger import log_open, log_close


class LiveExecutor:

    def __init__(self):
        self.kite = get_kite()
        self._entry_data = {}

    # ---------------- VERIFY & MANAGE ORDER ----------------
    def _wait_for_complete(self, order_id, retries=12, delay=0.5):
        """
        ब्रोकर से ऑर्डर का लाइव स्टेटस चेक करता है।
        यदि निर्धारित समय में COMPLETE नहीं होता, तो सुरक्षा के लिए उसे CANCEL कर देता है।
        """
        status = "UNKNOWN"
        for _ in range(retries):
            try:
                history = self.kite.order_history(order_id)
                if history:
                    last = history[-1]
                    status = last.get("status", "UNKNOWN")

                    if status == "COMPLETE":
                        print(f"ℹ️ FORENSIC LOG: Order {order_id} status is {status}")
                        return last

                    if status in ("REJECTED", "CANCELLED", "INVALID"):
                        print(f"❌ ORDER FAILED ON BROKER SIDE: {status}")
                        return None

            except Exception as e:
                print("⚠️ VERIFY ERROR:", e)

            time.sleep(delay)

        # 🚨 [SAFETY TRIGGER] — अगर ऑर्डर अभी भी OPEN/PENDING है, तो तुरंत कैंसिल करें
        print(f"⏳ ORDER TIMEOUT ({retries * delay}s) | Status: {status} | Initiating Safety Cancellation...")
        try:
            self.kite.cancel_order(variety=self.kite.VARIETY_REGULAR, order_id=order_id)
            print(f"🛑 SAFETY NET: Pending Order {order_id} successfully cancelled from Exchange.")
        except Exception as e:
            print(f"🔥 CRITICAL: Failed to cancel timed-out order {order_id}! Manual intervention required: {e}")

        return None

    # ---------------- PLACE ORDER ----------------
    def place(self, symbol, side, qty, price=None, tag=None, retries=12, delay=0.5):
        """लाइव मार्केट में ऑर्डर प्लेस करता है और 100% कम्प्लीट होने पर ही स्टेट लॉक करता है।"""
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
                order_type=self.kite.ORDER_TYPE_LIMIT,
                price=price
            )

            # ✅ Verify broker execution with custom limits
            order = self._wait_for_complete(order_id, retries=retries, delay=delay)

            if order is None:
                print(f"❌ ENTRY REJECTED: Order {order_id} could not complete or was auto-cancelled.")
                return None

            executed_price = order.get("average_price") or price

            # स्टेट मेमोरी में ओरिजिनल एंट्री साइड ('BUY'/'SELL') भी स्टोर कर रहे हैं
            self._entry_data[order_id] = {
                "price": executed_price,
                "side": side,
                "type": "CE" if symbol.endswith("CE") else "PE"
            }

            log_open(
                trade_id=order_id,
                order_id=order_id,
                symbol=symbol,
                side=side,
                qty=qty,
                price=executed_price
            )

            print(f"✅ LIVE ENTRY CONFIRMED: {symbol} {side} x{qty} @ {executed_price}")

            return {
                "trade_id": order_id,
                "order_id": order_id,
                "entry_price": executed_price,
            }

        except Exception as e:
            print("❌ LIVE ENTRY EXECUTION CRASHED:", e)
            return None

    # ---------------- EXIT ----------------
    def exit(self, trade_id, symbol, side, qty, exit_price, reason, retries=15, delay=0.4):
        """खुली हुई पोजीशन को सुरक्षित रूप से एग्जिट करता है, टाइमआउट होने पर ऑर्डर कैंसिल करता है।"""
        try:
            exit_side = "SELL" if side == "BUY" else "BUY"

            transaction_type = (
                self.kite.TRANSACTION_TYPE_BUY
                if exit_side == "BUY"
                else self.kite.TRANSACTION_TYPE_SELL
            )

            exit_order_id = self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                exchange=self.kite.EXCHANGE_NFO,
                tradingsymbol=symbol,
                transaction_type=transaction_type,
                quantity=qty,
                product=self.kite.PRODUCT_MIS,
                order_type=self.kite.ORDER_TYPE_LIMIT,
                price=exit_price
            )

            # ✅ Verify exit execution from broker
            exit_order = self._wait_for_complete(exit_order_id, retries=retries, delay=delay)

            if exit_order is None:
                print(f"❌ EXIT FAILED/CANCELLED: Position might still be OPEN on broker terminal!")
                return None

            actual_exit = exit_order.get("average_price") or exit_price
            entry = self._entry_data.get(trade_id)

            if entry:
                # 🔄 [DIRECTIONAL PNL FIXED] - एंट्री साइड के आधार पर PnL कैलकुलेशन
                if entry["side"] == "BUY":
                    pnl = actual_exit - entry["price"]
                else:
                    pnl = entry["price"] - actual_exit

                log_close(
                    trade_id=trade_id,
                    order_id=exit_order_id,
                    price=actual_exit,
                    reason=reason,
                    pnl=pnl
                )

                log_trade({
                    "engine": "LABOUR",
                    "symbol": symbol,
                    "premium_pnl": round(pnl, 2),
                    "type": entry["type"]
                })

                self._entry_data.pop(trade_id, None)

            print(f"🧹 EXIT LIVE VERIFIED: {symbol} @ {actual_exit} | Reason: {reason}")

            return {
                "exit_order_id": exit_order_id,
                "exit_price": actual_exit,
                "pnl": pnl if entry else 0
            }

        except Exception as e:
            print("❌ EXIT CRITICAL ERROR:", e)
            return None

    # ---------------- LTP ----------------
    def ltp(self, symbol):
        """किसी विशेष सिंबल का लास्ट ट्रेडेड प्राइस (LTP) फेच करता है।"""
        try:
            kite_symbol = f"NFO:{symbol}"
            data = self.kite.ltp(kite_symbol)
            return data[kite_symbol]["last_price"]

        except Exception as e:
            print(f"❌ LTP FAILED {symbol}:", e)
            return None
