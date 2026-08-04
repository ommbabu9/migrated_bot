# 🧠 SIMPLE PROFIT BRAIN

def decide_trade(flow, momentum):
    """
    Clean + Fast + Profit focused brain
    """

    # 🔥 STRONG TREND
    if flow < -20 and momentum == "DOWN":
        return {"engine": "LABOUR", "direction": "PE"}

    if flow > 20 and momentum == "UP":
        return {"engine": "LABOUR", "direction": "CE"}

    # 🔥 MEDIUM ENTRY
    if flow < -15:
        return {"engine": "LABOUR", "direction": "PE"}

    if flow > 15:
        return {"engine": "LABOUR", "direction": "CE"}

    return None
