def select_strike(direction, spot, confidence):
    """
    POWER + HIGH CONFIDENCE → OTM
    else → ATM
    """
    base = round(spot / 50) * 50

    if confidence >= 90:
        if direction == "BULL":
            return base + 50   # OTM CE
        else:
            return base - 50   # OTM PE

    return base  # ATM
