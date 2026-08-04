def run_trade(decision):
    if not decision:
        return

    direction = decision.get("direction")

    if direction == "CE":
        print("🚀 EXECUTE BUY CE")

    elif direction == "PE":
        print("🔻 EXECUTE BUY PE")

    else:
        print("⚠️ NO TRADE")
