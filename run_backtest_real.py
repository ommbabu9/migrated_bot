import pandas as pd

# 📊 LOAD DATA
df = pd.read_csv("option_bot/data/backtest/nifty_1m/nifty_1m_1month.csv")

# अगर तुम्हारा zip वाला use करना है:
# df = pd.read_csv("live_1m_candles.csv")


def get_flow(prev_close, close):
    return close - prev_close


balance = 0
trades = 0
wins = 0
losses = 0

f1 = f2 = f3 = 0

position = None
entry_price = 0

for i in range(1, len(df)):

    prev_close = df.iloc[i-1]["close"]
    close = df.iloc[i]["close"]

    flow = get_flow(prev_close, close)

    # shift memory
    f3 = f2
    f2 = f1
    f1 = flow

    decision = None

    # 🔥 REAL REVERSAL LOGIC
    if f3 < -20 and f2 < -10 and f1 > 15:
        decision = "BUY"

    elif f3 > 20 and f2 > 10 and f1 < -15:
        decision = "SELL"

    # ENTRY
    if decision and position is None:
        position = decision
        entry_price = close
        trades += 1

    # EXIT LOGIC
    if position:

        move = close - entry_price

        if position == "SELL":
            move = -move

        # SL
        if move <= -20:
            balance -= 20
            losses += 1
            position = None

        # TARGET
        elif move >= 30:
            balance += 30
            wins += 1
            position = None

# RESULT
print("\n📊 RESULT")
print("Trades:", trades)
print("Wins:", wins)
print("Losses:", losses)

if trades > 0:
    print("Win Rate:", round(wins/trades*100, 2), "%")

print("PNL:", balance)
