import yfinance as yf

# NIFTY INDEX
data = yf.download("^NSEI", interval="1m", period="1d")

data = data.reset_index()

data.to_csv("nifty_1m.csv", index=False)

print("✅ NIFTY DATA SAVED → nifty_1m.csv")
