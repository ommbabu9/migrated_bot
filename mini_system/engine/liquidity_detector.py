"""
Liquidity Sweep Detector V1

Detects:
1. Upside liquidity sweep:
   Candle HIGH breaks confirmed swing HIGH,
   but CLOSE reclaims below that level.

2. Downside liquidity sweep:
   Candle LOW breaks confirmed swing LOW,
   but CLOSE reclaims above that level.

Observation/intelligence only.
Does NOT trigger trades directly.
"""


class LiquidityDetector:

    def __init__(self):
        self.last_sweep_key = None

    def detect(
        self,
        candle,
        last_high,
        last_low,
    ):
        result = {
            "liquidity": False,
            "side": None,
            "level": None,
            "direction": None,
        }

        high = candle.get("high")
        low = candle.get("low")
        close = candle.get("close")

        if high is None or low is None or close is None:
            return result

        # ==========================================
        # UPSIDE LIQUIDITY SWEEP
        #
        # Price trades above confirmed swing high
        # but closes back below it.
        #
        # Interpretation:
        # Buy-side liquidity taken.
        # Potential bearish reaction.
        # ==========================================
        if (
            last_high is not None
            and high > last_high
            and close < last_high
        ):
            key = (
                "UP",
                last_high,
                candle.get("time"),
            )

            if key != self.last_sweep_key:
                self.last_sweep_key = key

                result["liquidity"] = True
                result["side"] = "UP"
                result["level"] = last_high
                result["direction"] = "BEARISH"

        # ==========================================
        # DOWNSIDE LIQUIDITY SWEEP
        #
        # Price trades below confirmed swing low
        # but closes back above it.
        #
        # Interpretation:
        # Sell-side liquidity taken.
        # Potential bullish reaction.
        # ==========================================
        elif (
            last_low is not None
            and low < last_low
            and close > last_low
        ):
            key = (
                "DOWN",
                last_low,
                candle.get("time"),
            )

            if key != self.last_sweep_key:
                self.last_sweep_key = key

                result["liquidity"] = True
                result["side"] = "DOWN"
                result["level"] = last_low
                result["direction"] = "BULLISH"

        print(
            "[LIQUIDITY] "
            f"TIME={candle.get('time')} "
            f"HIGH={high} "
            f"LOW={low} "
            f"CLOSE={close} "
            f"LAST_HIGH={last_high} "
            f"LAST_LOW={last_low} "
            f"SWEEP={result['liquidity']} "
            f"SIDE={result['side']} "
            f"LEVEL={result['level']} "
            f"DIR={result['direction']}"
        )

        return result
