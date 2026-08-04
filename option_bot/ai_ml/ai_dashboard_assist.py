from pathlib import Path
from collections import Counter
import json

log_file = Path("option_bot/logs/paper_live.log")
trade_file = Path("option_bot/logs/trades.jsonl")
sl_file = Path("option_bot/logs/sl_history.jsonl")

# ==============================
# MARKET MODE ANALYSIS
# ==============================

modes = Counter()

if log_file.exists():

    with open(log_file, errors="ignore") as f:

        for line in f:

            if "mode=" in line:

                try:

                    mode = (
                        line.split("mode=")[1]
                        .split()[0]
                        .strip()
                    )

                    modes[mode] += 1

                except:
                    pass

dominant_mode = "UNKNOWN"

if modes:
    dominant_mode = modes.most_common(1)[0][0]

# ==============================
# TRADE ANALYSIS
# ==============================

wins = 0
losses = 0
total_pnl = 0

if trade_file.exists():

    with open(trade_file) as f:

        for line in f:

            if not line.strip():
                continue

            data = json.loads(line)

            pnl = float(
                data.get("premium_pnl", 0)
            )

            total_pnl += pnl

            if pnl > 0:
                wins += 1
            else:
                losses += 1

# ==============================
# AI MEMORY
# ==============================

fake = 0
real = 0

if sl_file.exists():

    with open(sl_file) as f:

        for line in f:

            if not line.strip():
                continue

            data = json.loads(line)

            result = data.get("result")

            if result == "FAKE_SHAKEOUT":
                fake += 1

            elif result == "REAL_REVERSAL":
                real += 1

# ==============================
# AI THOUGHTS
# ==============================

thoughts = []

if dominant_mode == "TRAP_HEAVY":
    thoughts.append(
        "आज मार्केट trap-heavy behavior दिखा रहा है।"
    )

elif dominant_mode == "SIDEWAYS":
    thoughts.append(
        "मार्केट अभी confused और sideways zone में है।"
    )

elif dominant_mode == "BALANCED":
    thoughts.append(
        "मार्केट balanced है लेकिन अचानक reversal संभव है।"
    )

if fake > real:
    thoughts.append(
        "SL जल्दी hit हो रहा है लेकिन recovery भी दिखाई दे रही है।"
    )

if total_pnl < 0:
    thoughts.append(
        "आज defensive trading ज्यादा सुरक्षित होता।"
    )

if wins > losses:
    thoughts.append(
        "आज कुछ momentum moves साफ पकड़ में आए।"
    )

# ==============================
# OUTPUT
# ==============================

print("\n========== AI DASHBOARD ==========\n")

print(f"DOMINANT MODE : {dominant_mode}")
print(f"WINS          : {wins}")
print(f"LOSSES        : {losses}")
print(f"TOTAL PNL     : {round(total_pnl,2)}")

print(f"\nFAKE SHAKEOUT : {fake}")
print(f"REAL REVERSAL : {real}")

print("\n🧠 AI THOUGHTS:\n")

if thoughts:

    for t in thoughts:
        print(f"• {t}")

else:

    print("• AI अभी observation mode में है।")

print("\n==================================\n")
