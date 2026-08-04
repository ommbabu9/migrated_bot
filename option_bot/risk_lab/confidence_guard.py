# option_bot/risk/confidence_guard.py
# STEP-15 + STEP-16 : SCORE BASED CONFIDENCE + CONFIDENCE TIER
# Jai Jagannath 🙏

def confidence_score(window):
    bodies = [abs(c["close"] - c["open"]) for c in window]
    ranges = [abs(c["high"] - c["low"]) for c in window]

    body_ratio = sum(bodies) / (sum(ranges) + 1e-6)

    if body_ratio >= 0.45:
        return 2   # STRONG
    elif body_ratio >= 0.30:
        return 1   # OK
    return 0       # WEAK


def is_low_confidence(window):
    """
    STEP-15
    Returns True if confidence is too low for entry
    """
    return confidence_score(window) == 0


# backward compatibility (old code safety)
is_very_low_confidence = is_low_confidence


# -------------------------------------------------
# STEP-16 ADDITION (IMPORTANT)
def confidence_tier(window):
    """
    STEP-16
    Returns confidence level as string
    """
    score = confidence_score(window)

    if score == 2:
        return "STRONG"
    elif score == 1:
        return "OK"
    return "WEAK"
