class FlowV2:
    """
    Experimental Flow V2
    Phase-2
    """

    def calculate(self, candle, flow):

        score = flow

        # Candle Strength
        body = candle["close"] - candle["open"]

        if body > 5:
            score += 2
        elif body < -5:
            score -= 2

        # Close Position
        rng = candle["high"] - candle["low"]

        if rng > 0:
            close_pos = (candle["close"] - candle["low"]) / rng

            if close_pos > 0.80:
                score += 1.5
            elif close_pos < 0.20:
                score -= 1.5

        return round(score, 2)
