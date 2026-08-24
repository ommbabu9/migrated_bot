"""
Break Of Structure (BOS) Detector
"""


class BOSDetector:

    def __init__(self):
        self.last_bos_key = None

    def detect(
        self,
        trend,
        current_close,
        last_high,
        last_low,
    ):

        result = {
            "bos": False,
            "direction": None,
        }

        # Bullish BOS
        if last_high is not None and current_close > last_high:

            key = ("UP", last_high)

            if key != self.last_bos_key:
                self.last_bos_key = key
                result["bos"] = True
                result["direction"] = "BULLISH"

        # Bearish BOS
        elif last_low is not None and current_close < last_low:

            key = ("DOWN", last_low)

            if key != self.last_bos_key:
                self.last_bos_key = key
                result["bos"] = True
                result["direction"] = "BEARISH"

        print(
            "[BOS] "
            f"TREND={trend} "
            f"CLOSE={current_close} "
            f"LAST_HIGH={last_high} "
            f"LAST_LOW={last_low} "
            f"BOS={result['bos']} "
            f"DIR={result['direction']}"
        )

        return result
