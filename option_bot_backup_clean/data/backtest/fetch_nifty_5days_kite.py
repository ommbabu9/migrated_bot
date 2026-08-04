from datetime import datetime, timedelta
import pandas as pd
from option_bot.token_manager import get_kite

kite = get_kite()

# NIFTY 50 instrument token
NIFTY_TOKEN = 256265

to_date = datetime.now()
from_date = to_date - timedelta(days=7)

print("📥 Fetching NIFTY 1-minute data from Kite...")

data = kite.historical_data(
    instrument_token=NIFTY_TOKEN,
    from_date=from_date,
    to_date=to_date,
    interval="minute"
)

df = pd.DataFrame(data)

if df.empty:
    print("❌ No data received")
    exit(1)

df.rename(columns={"date": "datetime"}, inplace=True)

OUT_FILE = "option_bot/data/backtest/nifty_1m/nifty_1m_5days_NEW.csv"
df.to_csv(OUT_FILE, index=False)

print(f"✅ Saved {len(df)} rows → {OUT_FILE}")
