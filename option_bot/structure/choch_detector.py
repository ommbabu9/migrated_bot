"""
Change Of Character (CHOCH) Detector
"""


class CHOCHDetector:

    def __init__(self):
        self.last_choch_key = None

    def detect(
        self,
        trend,
        current_close,
        last_high,
        last_low,
    ):

        result = {
            "choch": False,
            "direction": None,
        }

        # Bullish CHOCH
        if (    trend == "DOWN"    and last_high is not None    and current_close > last_high):

            key = ("UP", last_high)

            if key != self.last_choch_key:
                self.last_choch_key = key
                result["choch"] = True
                result["direction"] = "BULLISH"

        # Bearish CHOCH
        elif (    trend == "UP"    and last_low is not None    and current_close < last_low):

            key = ("DOWN", last_low)

            if key != self.last_choch_key:
                self.last_choch_key = key
                result["choch"] = True
                result["direction"] = "BEARISH"

        print(
            "[CHOCH] "
            f"TREND={trend} "
            f"CLOSE={current_close} "
            f"LAST_HIGH={last_high} "
            f"LAST_LOW={last_low} "
            f"CHOCH={result['choch']} "
            f"DIR={result['direction']}"
        )

        return result
