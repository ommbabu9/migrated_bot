# =========================================
# 🧠 SL OBSERVER (AI MEMORY)
# =========================================

import json

from datetime import datetime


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
        current_price
    ):

        self.active_sl = {

            "direction": direction,

            "sl_price": sl_price,

            "hit_price": current_price,

            "candles": [],

            "status": "OBSERVING",

            "time": str(datetime.now())
        }

        print(
            f"[SL OBSERVER] 👀 START "
            f"{direction} | SL={sl_price}"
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

        # observe only next 5 candles
        if len(self.active_sl["candles"]) < 5:
            return

        direction = self.active_sl["direction"]

        candles = self.active_sl["candles"]

        final_price = candles[-1]

        # =================================
        # SHAKEOUT CHECK
        # =================================

        if direction == "CE":

            if (
                final_price
                >
                self.active_sl["sl_price"]
            ):

                result = "FAKE_SHAKEOUT"

            else:

                result = "REAL_REVERSAL"

        else:

            if (
                final_price
                <
                self.active_sl["sl_price"]
            ):

                result = "FAKE_SHAKEOUT"

            else:

                result = "REAL_REVERSAL"

        print(
            f"[SL OBSERVER] 📊 RESULT = {result}"
        )

        print(
            f"[SL OBSERVER] candles = {candles}"
        )

        # =================================
        # SAVE AI MEMORY
        # =================================

        save_data = {

            "time":
                self.active_sl["time"],

            "direction":
                direction,

            "sl_price":
                self.active_sl["sl_price"],

            "hit_price":
                self.active_sl["hit_price"],

            "candles":
                candles,

            "result":
                result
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
                "[SL OBSERVER] 💾 SAVED"
            )

        except Exception as e:

            print(
                f"[SL OBSERVER] ❌ SAVE ERROR {e}"
            )

        # reset
        self.active_sl = None
