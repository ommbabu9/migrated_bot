import json
from pathlib import Path

trade_file = Path("option_bot/logs/trades.jsonl")

total = 0
wins = 0
losses = 0
pnl = 0

ce = 0
pe = 0

if trade_file.exists():

    with open(trade_file) as f:

        for line in f:

            if not line.strip():
                continue

            data = json.loads(line)

            total += 1

            trade_pnl = float(
                data.get("premium_pnl", 0)
            )

            pnl += trade_pnl

            symbol = str(
                data.get("symbol", "")
            )

            if "CE" in symbol:
                ce += 1

            elif "PE" in symbol:
                pe += 1

            if trade_pnl > 0:
                wins += 1
            else:
                losses += 1

print("\n========== AI DAILY REVIEW ==========\n")

print(f"TOTAL TRADES : {total}")
print(f"WINS         : {wins}")
print(f"LOSSES       : {losses}")
print(f"TOTAL PNL    : {round(pnl,2)}")

print("\nTRADE TYPE ANALYSIS")

print(f"CE TRADES    : {ce}")
print(f"PE TRADES    : {pe}")

if pnl > 0:
    print("\nAI MARKET JUDGEMENT : POSITIVE DAY")

else:
    print("\nAI MARKET JUDGEMENT : DEFENSIVE DAY")

print("\n=====================================\n")
