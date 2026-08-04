# option_bot/runtime/confidence_engine.py

def get_confidence(market_state, wave):
    """
    Simple confidence scoring (1–5)
    """

    score = 1

    # Market contribution
    if market_state == "TRENDING":
        score += 2
    elif market_state == "EXPLOSIVE":
        score += 3

    # Wave contribution
    if wave == "VALID":
        score += 1
    elif wave == "POWER":
        score += 2

    # Cap max
    if score > 5:
        score = 5

    return score
