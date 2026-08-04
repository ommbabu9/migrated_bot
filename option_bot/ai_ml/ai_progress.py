import json
from pathlib import Path

sl_file = Path("option_bot/logs/sl_history.jsonl")

total = 0
fake = 0
real = 0

if sl_file.exists():

    with open(sl_file) as f:

        for line in f:

            if not line.strip():
                continue

            total += 1

            data = json.loads(line)

            result = data.get("result")

            if result == "FAKE_SHAKEOUT":
                fake += 1

            elif result == "REAL_REVERSAL":
                real += 1

print("\n========== AI PROGRESS ==========\n")

print(f"TOTAL AI MEMORIES   : {total}")
print(f"FAKE SHAKEOUTS      : {fake}")
print(f"REAL REVERSALS      : {real}")

remaining = max(0, 200 - total)

print(f"\nTRADES LEFT FOR AI EVOLUTION : {remaining}")

if total < 200:

    print("\nAI STATUS : OBSERVATION MODE")
    print("AI PERMISSION : BLOCKED")

else:

    print("\nAI STATUS : READY FOR REVIEW")
    print("AI PERMISSION : CAN REQUEST")

print("\n================================\n")
