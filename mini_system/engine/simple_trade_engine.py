"""
Simple Trade Engine

Rules

1. Structure
2. Liquidity Sweep
3. Confirmation Candle
4. Trade
"""

from mini_system.engine.candle_confirmation import CandleConfirmation

class SimpleTradeEngine:

    def __init__(self):
        pass

    def evaluate(
        self,
        structure,
        liquidity,
        prev_candle,
        candle,
        confirmation_history
    ):

        bull = CandleConfirmation.reaction(prev_candle, candle, liquidity)
        bear = CandleConfirmation.reaction(prev_candle, candle, liquidity)

        bull_ok = bull["ok"] and bull["direction"] == "BULLISH"
        bear_ok = bear["ok"] and bear["direction"] == "BEARISH"

        bull_name = bull["pattern"]
        bear_name = bear["pattern"]

        liquidity_valid = liquidity.get("valid", False)
        liquidity_time = liquidity.get("time")
        liquidity_age = liquidity.get("age", 999)

        print(
            f"[MINI] HISTORY={len(confirmation_history)} "
            f"TIMES={[c.get('time') for c in confirmation_history]}"
        )

        if liquidity_age == 0:
            print("[MINI] CONFIRMATION #1")
        elif liquidity_age == 1:
            print("[MINI] CONFIRMATION #2")
        elif liquidity_age == 2:
            print("[MINI] CONFIRMATION #3")
        else:
            print(f"[MINI] AGE={liquidity_age}")

        # Confirmation is accepted only when it belongs
        # to the current liquidity event.
        if (
            liquidity_valid
            and liquidity_time is not None
            and str(candle.get("time")) != str(liquidity_time)
        ):
            liquidity_valid = False


        # BUY
        if (
            structure == "UP"
            and liquidity_valid
              and liquidity.get("direction") == "BULLISH"
            and bull_ok
        ):
            return {
                "signal": "CE",
                "entry": candle["close"],
                "sl": liquidity.get("level", candle["low"]),
                "reason": f"STRUCTURE + LIQUIDITY + {bull_name}"
            }

        # SELL
        if (
            structure == "DOWN"
            and liquidity_valid
              and liquidity.get("direction") == "BEARISH"
            and bear_ok
        ):
            return {
                "signal": "PE",
                "entry": candle["close"],
                "sl": liquidity.get("level", candle["high"]),
                "reason": f"STRUCTURE + LIQUIDITY + {bear_name}"
            }

        return None


if __name__ == "__main__":
    print("✅ Simple Trade Engine Ready")
