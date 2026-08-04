import json
import csv
from datetime import datetime

INPUT = "option_bot/logs/trades.jsonl"
OUTPUT = "option_bot/analytics/equity_curve.csv"

equity = 0

rows = []

with open(INPUT) as f:

    for line in f:

        try:
            t = json.loads(line)

            pnl = float(
                t.get("premium_pnl", 0)
            )

            equity += pnl

            rows.append({

                "timestamp":
                t.get("_logged_at", ""),

                "engine":
                t.get("engine", "UNKNOWN"),

                "pnl": pnl,

                "equity": round(equity, 2)

            })

        except:
            pass

with open(OUTPUT, "w", newline="") as f:

    writer = csv.DictWriter(

        f,

        fieldnames=[
            "timestamp",
            "engine",
            "pnl",
            "equity"
        ]
    )

    writer.writeheader()

    writer.writerows(rows)

print("✅ equity_curve.csv generated")
print("Trades:", len(rows))
print("Final Equity:", round(equity,2))
