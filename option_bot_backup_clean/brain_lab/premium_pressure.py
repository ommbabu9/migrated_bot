# option_bot/brain/premium_pressure.py
# Premium Pressure Analyzer
# CE vs PE dominance
# Jai Jagannath 🙏

def premium_pressure(ce_prices, pe_prices):
    """
    ce_prices, pe_prices: list of last traded premiums (floats)
    returns: 'CE_DOMINANT', 'PE_DOMINANT', 'NEUTRAL'
    """

    if len(ce_prices) < 3 or len(pe_prices) < 3:
        return "NEUTRAL"

    ce_trend = ce_prices[-1] - ce_prices[0]
    pe_trend = pe_prices[-1] - pe_prices[0]

    # Strong dominance threshold
    if ce_trend > abs(pe_trend) * 1.2 and ce_trend > 0:
        return "CE_DOMINANT"

    if pe_trend > abs(ce_trend) * 1.2 and pe_trend > 0:
        return "PE_DOMINANT"

    return "NEUTRAL"
