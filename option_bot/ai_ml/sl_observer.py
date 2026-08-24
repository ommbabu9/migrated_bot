# =========================================
# 🧠 AI SL OBSERVER (RESEARCH MODE)
# =========================================

import json

from datetime import datetime

import option_bot.runtime.shared_state as shared_state


class SLObserver:

    def __init__(self):

        self.active_sl = None

        self.history_file = (
            "option_bot/logs/sl_history.jsonl"
        )

    # =====================================
    # REGISTER SL EVENT
    # =====================================

    def register_sl(
        self,
        direction,
        sl_price,
        current_price,
        confidence=None,
        market_mode=None,
        entry_price=None,
        sl_hits=None,
        trade_id=None,
        symbol=None,
        latest_flow=None,
        latest_trend=None,
        latest_zone=None,
        latest_market_mode=None,
        latest_confidence=None,
        premium_history=None
    ):

        # ==========================================================
        # NSE SESSION GUARD
        # Forensic observer memory only: 09:15 - 15:30 IST
        # Does NOT change actual broker exit execution.
        # ==========================================================
        now = datetime.now()
        minutes = now.hour * 60 + now.minute

        if not (555 <= minutes <= 930):
            print(
                "[AI OBSERVER] BLOCKED OUTSIDE NSE SESSION "
                f"| TIME={now.strftime('%Y-%m-%d %H:%M:%S')}"
            )
            return

        # ==========================================================
        # DUPLICATE ACTIVE-SL GUARD
        # ==========================================================
        if self.active_sl is not None:
            if (
                self.active_sl.get("trade_id") == trade_id
                and self.active_sl.get("symbol") == symbol
            ):
                print(
                    "[AI OBSERVER] DUPLICATE SL MEMORY BLOCKED "
                    f"| SYMBOL={symbol} | TRADE_ID={trade_id}"
                )
                return

        self.active_sl = {

            "direction": direction,

            "sl_price": sl_price,

            "hit_price": current_price,

            "flow_at_sl": shared_state.latest_flow,

            "confidence": confidence,

            "market_mode": market_mode,

            "entry_price": entry_price,

            "sl_hits": sl_hits,

            "trade_id": trade_id,
            "symbol": symbol,
            "latest_flow": latest_flow,
            "latest_trend": latest_trend,
            "latest_zone": latest_zone,
            "latest_market_mode": latest_market_mode,
            "latest_confidence": latest_confidence,
            "premium_history": premium_history,

            "candles": [],

            "max_recovery": 0,

            "max_adverse": 0,

            "same_direction_continuation": False,

            "temporary_pullback_detected": False,

            "trend_strength": "UNKNOWN",

            "premium_recovered": False,

            "status": "OBSERVING",

            "time": str(datetime.now())
        }

        print(
            f"[AI OBSERVER] 👀 START "
            f"{direction} | "
            f"SL={sl_price} | "
            f"FLOW={shared_state.latest_flow}"
        )

    # =====================================
    # OBSERVE NEXT CANDLES
    # =====================================

    def observe_candle(self, close_price):

        if not self.active_sl:
            return

        self.active_sl["candles"].append(
            close_price
        )

        direction = self.active_sl["direction"]

        hit_price = self.active_sl["hit_price"]

        # =====================================
        # RECOVERY / DAMAGE TRACK
        # =====================================

        if direction == "CE":

            recovery = close_price - hit_price

            adverse = hit_price - close_price

        else:

            recovery = hit_price - close_price

            adverse = close_price - hit_price

        if recovery > self.active_sl["max_recovery"]:

            self.active_sl["max_recovery"] = recovery

        if adverse > self.active_sl["max_adverse"]:

            self.active_sl["max_adverse"] = adverse

        # ==========================
        # 🧠 AI CONTINUATION MEMORY
        # ==========================

        if recovery >= 8:

            self.active_sl[
                "premium_recovered"
            ] = True

        if recovery >= 12:

            self.active_sl[
                "same_direction_continuation"
            ] = True

        if (
            recovery >= 5
            and adverse <= 5
        ):

            self.active_sl[
                "temporary_pullback_detected"
            ] = True

        if recovery >= 15:

            self.active_sl[
                "trend_strength"
            ] = "STRONG"

        elif recovery >= 8:

            self.active_sl[
                "trend_strength"
            ] = "MEDIUM"

        else:

            self.active_sl[
                "trend_strength"
            ] = "WEAK"

        # observe only next 5 candles
        if len(self.active_sl["candles"]) < 5:
            return

        candles = self.active_sl["candles"]

        final_price = candles[-1]

        # =====================================
        # SHAKEOUT CHECK
        # =====================================

        if direction == "CE":

            if final_price > self.active_sl["sl_price"]:

                result = "FAKE_SHAKEOUT"

                ai_judgement = (
                    "SL MAY BE EARLY"
                )

            else:

                result = "REAL_REVERSAL"

                ai_judgement = (
                    "EXIT LOOKS CORRECT"
                )

        else:

            if final_price < self.active_sl["sl_price"]:

                result = "FAKE_SHAKEOUT"

                ai_judgement = (
                    "SL MAY BE EARLY"
                )

            else:

                result = "REAL_REVERSAL"

                ai_judgement = (
                    "EXIT LOOKS CORRECT"
                )

        print(
            f"[AI OBSERVER] 📊 RESULT = {result}"
        )

        print(
            f"[AI OBSERVER] 🧠 JUDGEMENT = "
            f"{ai_judgement}"
        )

        print(
            f"[AI OBSERVER] 📈 RECOVERY = "
            f"{round(self.active_sl['max_recovery'], 2)}"
        )

        print(
            f"[AI OBSERVER] 📉 ADVERSE = "
            f"{round(self.active_sl['max_adverse'], 2)}"
        )

        # =====================================
        # SAVE AI MEMORY
        # =====================================

        save_data = {

            "time":
                self.active_sl["time"],

            "direction":
                direction,

            "sl_price":
                self.active_sl["sl_price"],

            "hit_price":
                self.active_sl["hit_price"],

            "flow_at_sl":
                self.active_sl["flow_at_sl"],

            "confidence":
                self.active_sl["confidence"],

            "market_mode":
                self.active_sl["market_mode"],

            "entry_price":
                self.active_sl["entry_price"],

            "trade_id":
                self.active_sl["trade_id"],

            "symbol":
                self.active_sl["symbol"],

            "sl_hits":
                self.active_sl["sl_hits"],

            "candles":
                candles,

            "max_recovery":
                self.active_sl["max_recovery"],

            "max_adverse":
                self.active_sl["max_adverse"],

            "result":
                result,

            "ai_judgement":
                ai_judgement,

            "same_direction_continuation":
                self.active_sl[
                    "same_direction_continuation"
                ],

            "temporary_pullback_detected":
                self.active_sl[
                    "temporary_pullback_detected"
                ],

            "trend_strength":
                self.active_sl[
                    "trend_strength"
                ],

            "premium_recovered":
                self.active_sl[
                    "premium_recovered"
                ]
        }

        try:

            with open(
                self.history_file,
                "a"
            ) as f:

                f.write(
                    json.dumps(save_data)
                    + "\n"
                )

            print(
                "[AI OBSERVER] 💾 SAVED"
            )

        except Exception as e:

            print(
                f"[AI OBSERVER] ❌ SAVE ERROR {e}"
            )

        # reset
        self.active_sl = None
