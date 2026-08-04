import pandas as pd
import matplotlib.pyplot as plt
from datetime import time

CSV = "option_bot/data/backtest/nifty_1m/nifty_1m_1month.csv"

OPEN_START = time(9, 15)
FAIL_START = time(9, 45)
FAIL_END   = time(10, 0)

EXPANSION = 80
TARGET = 15
SL = 10

df = pd.read_csv(CSV)
df["time"] = pd.to_datetime(df["time"])

days = df["time"].dt.date.unique()

for day in days:

    day_df = df[df["time"].dt.date == day]

    open_leg = day_df[(day_df["time"].dt.time >= OPEN_START) & 
                      (day_df["time"].dt.time < FAIL_START)]

    fail_leg = day_df[(day_df["time"].dt.time >= FAIL_START) & 
                      (day_df["time"].dt.time <= FAIL_END)]

    if len(open_leg) < 20 or len(fail_leg) < 5:
        continue

    o_high = open_leg["high"].max()
    o_low  = open_leg["low"].min()
    o_open = open_leg.iloc[0]["open"]

    direction = None

    if o_high - o_open >= EXPANSION:
        direction = "SELL"
    elif o_open - o_low >= EXPANSION:
        direction = "BUY"
    else:
        continue

    entry = fail_leg.iloc[0]["close"]

    pnl = 0
    for _, row in fail_leg.iterrows():

        if direction == "SELL":
            if row["high"] >= entry + SL:
                pnl = -SL
                break
            if row["low"] <= entry - TARGET:
                pnl = TARGET
                break

        if direction == "BUY":
            if row["low"] <= entry - SL:
                pnl = -SL
                break
            if row["high"] >= entry + TARGET:
                pnl = TARGET
                break

    if pnl != 0:
        print(f"{day} → {direction} | Entry={entry} | PNL={pnl}")
