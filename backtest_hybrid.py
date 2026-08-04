import csv

# -----------------------------
# 📊 LOAD DATA
# -----------------------------
def load_data(file):
    data = []
    with open(file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append({
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"])
            })
    return data

# -----------------------------
# 🧠 FLOW
# -----------------------------
def get_flow(candle):
    return candle["close"] - candle["open"]

# -----------------------------
# 🥇 FAILED MOVE (TEMP)
# -----------------------------
def failed_move(candle):
    if candle["close"] > candle["open"]:
        return {"direction": "CE"}
    elif candle["close"] < candle["open"]:
        return {"direction": "PE"}
    return None

# -----------------------------
# 🥈 AUTO BRAIN (TEMP)
# -----------------------------
def auto_brain(flow, candle):
    if flow > 0:
        return {"direction": "CE"}
    elif flow < 0:
        return {"direction": "PE"}
    return None

# -----------------------------
# 💰 BACKTEST ENGINE
# -----------------------------
def run_backtest(data):

    pnl = 0
    trades = 0

    for i in range(len(data)):

        candle = data[i]
        flow = get_flow(candle)

        primary = failed_move(candle)
        secondary = auto_brain(flow, candle)

        if primary:

            # next candle check
            if i + 1 >= len(data):
                continue

            next_candle = data[i + 1]

            entry = candle["close"]
            exit_price = next_candle["close"]

            direction = primary["direction"]

            # lot logic
            lot = 1.0
            if not (secondary and primary["direction"] == secondary["direction"]):
                lot = 0.5

            # pnl calc
            if direction == "CE":
                if exit_price > entry:
                    pnl += 1 * lot
                else:
                    pnl -= 1 * lot

            elif direction == "PE":
                if exit_price < entry:
                    pnl += 1 * lot
                else:
                    pnl -= 1 * lot

            trades += 1

    return pnl, trades

# -----------------------------
# 🚀 RUN
# -----------------------------
data = load_data("data.csv")

pnl, trades = run_backtest(data)

print("TOTAL TRADES:", trades)
print("TOTAL PNL:", pnl)
