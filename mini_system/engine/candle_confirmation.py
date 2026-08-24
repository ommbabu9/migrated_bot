
class CandleConfirmation:

    @staticmethod
    def price_return(prev, cur, liquidity):
        """
        Placeholder for the future Price Return Engine.

        Future logic:
        - Structure context
        - Liquidity sweep
        - Return / rejection
        - Buyer/Seller control

        Currently returns None and does not affect trading.
        """
        if not liquidity:
            return None

        if not liquidity.get("valid", False):
            return None

        level = liquidity.get("level")

        if level is None:
            return None

        # -------------------------------------
        # Confirmation Window (placeholder)
        # Future:
        #   candle 1 -> check
        #   candle 2 -> check
        #   candle 3 -> check
        # After that, ignore this liquidity event.
        # -------------------------------------
        confirmation_window = 3

        price_return = False

        if liquidity.get("direction") == "BULLISH":
            price_return = cur["close"] > level

        elif liquidity.get("direction") == "BEARISH":
            price_return = cur["close"] < level

        # Future:
        # Buyer/Seller Control
        # Confirmation
        # Confidence

        if not price_return:
            return None

        # -------------------------------------
        # Buyer / Seller Control (placeholder)
        # -------------------------------------
        body = abs(cur["close"] - cur["open"])
        rng = cur["high"] - cur["low"]

        control = False
        direction = liquidity.get("direction")

        if rng > 0:
            body_ratio = body / rng

            if (
                direction == "BULLISH"
                and cur["close"] > cur["open"]
                and body_ratio >= 0.50
            ):
                control = True

            elif (
                direction == "BEARISH"
                and cur["close"] < cur["open"]
                and body_ratio >= 0.50
            ):
                control = True

        if not control:
            return None

        # Final decision will be added later.
        return None


    @staticmethod
    def bullish(prev, cur):
        body = abs(cur["close"] - cur["open"])
        upper = cur["high"] - max(cur["open"], cur["close"])
        lower = min(cur["open"], cur["close"]) - cur["low"]

        # Hammer
        if lower >= body * 2 and upper <= body:
            return True, "HAMMER"

        # Bullish Engulfing
        if (
            prev
            and prev["close"] < prev["open"]
            and cur["close"] > cur["open"]
            and cur["open"] <= prev["close"]
            and cur["close"] >= prev["open"]
        ):
            return True, "BULLISH_ENGULFING"

        return False, None

    @staticmethod
    def bearish(prev, cur):
        body = abs(cur["close"] - cur["open"])
        upper = cur["high"] - max(cur["open"], cur["close"])
        lower = min(cur["open"], cur["close"]) - cur["low"]

        # Shooting Star
        if upper >= body * 2 and lower <= body:
            return True, "SHOOTING_STAR"

        # Bearish Engulfing
        if (
            prev
            and prev["close"] > prev["open"]
            and cur["close"] < cur["open"]
            and cur["open"] >= prev["close"]
            and cur["close"] <= prev["open"]
        ):
            return True, "BEARISH_ENGULFING"

        return False, None

    @staticmethod
    def reaction(prev, cur, liquidity=None):
        """
        Generic price reaction after liquidity.
        For now this calls existing bullish/bearish logic.
        Later this will include rejection, doji, engulfing,
        strong body, pin bar, failed auction, etc.
        """
        if liquidity and not liquidity.get("valid", False):
            return {
                "ok": False,
                "direction": None,
                "pattern": "NO_LIQUIDITY"
            }

        # =====================================================
        # PRICE RETURN ENGINE (placeholder)
        # Structure
        # -> Liquidity Sweep
        # -> Price Return
        # -> Buyer/Seller Control
        # -> Confirmation
        #
        # Currently falls back to candle patterns.
        # =====================================================

        reaction = CandleConfirmation.price_return(
            prev,
            cur,
            liquidity,
        )

        if reaction is not None:
            return reaction

        bull, bull_name = CandleConfirmation.bullish(prev, cur)
        if bull:
            return {
                "ok": True,
                "direction": "BULLISH",
                "pattern": bull_name,
            }

        bear, bear_name = CandleConfirmation.bearish(prev, cur)
        if bear:
            return {
                "ok": True,
                "direction": "BEARISH",
                "pattern": bear_name,
            }

        return {
            "ok": False,
            "direction": None,
            "pattern": None,
        }

