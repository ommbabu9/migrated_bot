# experiments/twap_minute_test.py
# TWAP Minute Frame Test
# Price vs VWAP vs TWAP
# Jai Jagannath 🙏

import pandas as pd
import matplotlib
matplotlib.use("Agg")   # server safe
import matplotlib.pyplot as plt

CSV_PATH = "option_bot/data/backtest/nifty_1m/nifty_1m_5days.csv"
OUT_FILE = "experiments/twap_minute_test.png"

# -------- LOAD DATA --------
df = pd.read_csv(CSV_PATH)
df["time"] = pd.to_datetime(df["time"])

# ---- last trading day only ----
day = df["time"].dt.date.iloc[-1]
df = df[df["time"].dt.date == day].copy()

# -------- PRICE (average candle price) --------
df["price"] = (df["open"] + df["high"] + df["low"] + df["close"]) / 4

# -------- VWAP (price based, no volume) --------
df["vwap"] = df["price"].expanding().mean()

# -------- TWAP (time weighted) --------
df["twap"] = df["price"].rolling(window=15, min_periods=1).mean()

# -------- PLOT --------
plt.figure(figsize=(14,7))
plt.plot(df["time"], df["price"], label="Price", color="black", linewidth=1)
plt.plot(df["time"], df["vwap"], label="VWAP (Crowd)", color="blue", linewidth=2)
plt.plot(df["time"], df["twap"], label="TWAP (Big Player)", color="red", linewidth=2)

plt.title(f"NIFTY | Price vs VWAP vs TWAP | {day}")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(OUT_FILE)

print(f"✅ SAVED GRAPH → {OUT_FILE}")
