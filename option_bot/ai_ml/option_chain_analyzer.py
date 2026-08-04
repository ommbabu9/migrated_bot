class OptionChainAnalyzer:

    def analyze(self, rows):

        ce_total_oi = sum(
            row.get("ce_oi", 0)
            for row in rows
        )

        pe_total_oi = sum(
            row.get("pe_oi", 0)
            for row in rows
        )

        pcr = (
            round(pe_total_oi / ce_total_oi, 2)
            if ce_total_oi > 0
            else 0
        )

        ce_resistance = max(
            rows,
            key=lambda r: r.get("ce_oi", 0),
            default={"strike": None, "ce_oi": 0}
        )

        pe_support = max(
            rows,
            key=lambda r: r.get("pe_oi", 0),
            default={"strike": None, "pe_oi": 0}
        )

        oi_imbalance = pe_total_oi - ce_total_oi

        if oi_imbalance > 0:
            dominant_side = "PUT"
        elif oi_imbalance < 0:
            dominant_side = "CALL"
        else:
            dominant_side = "BALANCED"

        market_bias_score = 0

        if pcr > 1.10:
            market_bias_score += 40
        elif pcr < 0.90:
            market_bias_score -= 40

        if dominant_side == "PUT":
            market_bias_score += 30
        elif dominant_side == "CALL":
            market_bias_score -= 30

        market_bias_score = max(min(market_bias_score, 100), -100)

        if market_bias_score >= 25:
            market_bias = "BULLISH"
        elif market_bias_score <= -25:
            market_bias = "BEARISH"
        else:
            market_bias = "NEUTRAL"

        return {
            "ce_total_oi": ce_total_oi,
            "pe_total_oi": pe_total_oi,
            "pcr": pcr,
            "resistance": ce_resistance.get("strike"),
            "support": pe_support.get("strike"),
            "max_ce_oi": ce_resistance.get("ce_oi", 0),
            "max_pe_oi": pe_support.get("pe_oi", 0),
            "call_oi": ce_total_oi,
            "put_oi": pe_total_oi,
            "oi_imbalance": oi_imbalance,
            "dominant_side": dominant_side,
            "market_bias_score": market_bias_score,
            "market_bias": market_bias,
            "put_call_ratio_raw": (
                pe_total_oi / ce_total_oi if ce_total_oi else 0
            ),
        }


if __name__ == "__main__":

    sample = [
        {"strike": 24000, "ce_oi": 100, "pe_oi": 300},
        {"strike": 24050, "ce_oi": 500, "pe_oi": 200},
        {"strike": 24100, "ce_oi": 250, "pe_oi": 700},
    ]

    from pprint import pprint

    pprint(
        OptionChainAnalyzer().analyze(sample)
    )
