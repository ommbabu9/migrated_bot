import json
from collections import Counter
from pathlib import Path

sl_file = Path("option_bot/logs/sl_history.jsonl")

patterns = Counter()

if sl_file.exists():

    with open(sl_file) as f:

        for line in f:

            if not line.strip():
                continue

            data = json.loads(line)

            key = (
                data.get("direction"),
                data.get("result")
            )

            patterns[key] += 1

print("\n========== AI PATTERN JOURNAL ==========\n")

if not patterns:

    print("NO AI MEMORY YET")

else:

    for k, v in patterns.items():

        direction, result = k

        print(
            f"{direction} | {result} "
            f"→ {v} cases"
        )

print("\n========================================\n")
