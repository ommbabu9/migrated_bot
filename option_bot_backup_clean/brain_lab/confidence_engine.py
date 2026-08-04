# option_bot/brain/confidence_engine.py
# Confidence scoring engine
# POWER + PREMIUM + STRUCTURE
# Jai Jagannath 🙏

def confidence_score(is_power, premium_state, pa_state):
    score = 0

    # POWER candle weight
    if is_power:
        score += 40

    # Premium dominance
    if premium_state in ("CE_DOMINANT", "PE_DOMINANT"):
        score += 40

    # PA structure
    if pa_state in ("TREND", "BREAKOUT"):
        score += 20
    elif pa_state == "FIGHT":
        score += 5

    return score
