class MarketIntentEngine:
    """
    Converts raw structure events into a single market intent.
    Observation only. No trading decisions here.
    """

    def detect(
        self,
        trend,
        bos,
        bos_direction,
        choch,
        choch_direction,
        liquidity,
        liquidity_side,
        order_block,
    ):
        intent = "NEUTRAL"
        strength = 0
        reason = []

        # -------------------------------
        # Reversal Intent
        # -------------------------------
        if liquidity and choch:

            if (
                liquidity_side in ("LOW", "DOWN", "BELOW", "SELL")
                and choch_direction == "BULLISH"
            ):
                intent = "REVERSAL_UP"
                strength += 40
                reason.append("LIQUIDITY+CHOCH")

            elif (
                liquidity_side in ("HIGH", "UP", "ABOVE", "BUY")
                and choch_direction == "BEARISH"
            ):
                intent = "REVERSAL_DOWN"
                strength += 40
                reason.append("LIQUIDITY+CHOCH")

        # -------------------------------
        # Continuation Intent
        # -------------------------------
        elif bos:

            if bos_direction in ("UP", "BULLISH"):
                intent = "CONTINUATION_UP"
                strength += 30
                reason.append("BOS")

            elif bos_direction in ("DOWN", "BEARISH"):
                intent = "CONTINUATION_DOWN"
                strength += 30
                reason.append("BOS")

        # -------------------------------
        # Order Block Confirmation
        # -------------------------------
        if (
            order_block
            and isinstance(order_block, dict)
            and order_block.get("valid")
        ):
            strength += 10
            reason.append("ORDER_BLOCK")

        return {
            "intent": intent,
            "strength": strength,
            "reason": reason,
        }
