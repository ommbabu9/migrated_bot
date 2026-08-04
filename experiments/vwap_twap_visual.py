# experiments/vwap_twap_visual.py
# VWAP vs TWAP visual experiment (SERVER SAFE)
# Jai Jagannath 🙏

import pandas as pd
import matplotlib
matplotlib.use("Agg")   # headless server fix
import matplotlib.pyplot as plt

CSV_PATH = "option_bot/data/backtest/nifty_1m/nifty_1m_5days.csv"
OUT_FILE = "experiments/vwap_twap_visual.png"

# -------- LOAD DATA --------
df = pd.read_csv(CSV_PATH)
df["time"] = pd.to_datetime(df["time"])

# ---- pick LAST trading day ----
day = df["time"].dt.date.iloc[-1]
df = df[df["time"].dt.date == day].copy()

# -------- PRICE --------
df["price"] = (df["open"] + df["high"] + df["low"] + df["close"]) / 4

# -------- VWAP (crowd proxy) --------
df["vwap"] = df["price"].expanding().mean()

# -------- TWAP (operator proxy) --------
df["twap"] = df["close"].expanding().mean()

# -------- PLOT --------
plt.figure(figsize=(14, 7))
plt.plot(df["time"], df["close"], label="Price (Close)", linewidth=1)
plt.plot(df["time"], df["vwap"], label="VWAP (Crowd Avg)", linestyle="--")
plt.plot(df["time"], df["twap"], label="TWAP (Operator Avg)", linestyle=":")

plt.title(f"NIFTY VWAP vs TWAP | {day}")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(OUT_FILE)
print(f"✅ SAVED GRAPH → {OUT_FILE}")
