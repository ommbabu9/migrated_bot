import re
from pathlib import Path

files = sorted(Path("option_bot/archive").glob("*/paper_live.log"))

print("FILES FOUND:", len(files))

samples = []

for file in files:
    print("Checking:", file)

    try:
        lines = file.read_text(errors="ignore").splitlines()
    except Exception as e:
        print("Skip:", e)
        continue

    for i, line in enumerate(lines):

        if "TARGET HIT" not in line:
            continue

        print("FOUND TARGET:", line)

        m = re.search(r'EXIT=([0-9.]+)', line)
        if not m:
            print("NO EXIT PRICE")
            continue

        target_price = float(m.group(1))
        future_prices = []

        for j in range(i + 1, min(i + 80, len(lines))):

            if "🟢 ENTRY SET" in lines[j]:
                break

            if "📈 LIVE PREMIUM" in lines[j]:
                p = re.search(r'= ([0-9.]+)', lines[j])
                if p:
                    future_prices.append(float(p.group(1)))

        print("FUTURE COUNT:", len(future_prices))

        if not future_prices:
            continue

        max_future = max(future_prices)
        min_future = min(future_prices)

        extra = round(max_future - target_price, 2)
        drawdown = round(target_price - min_future, 2)

        samples.append((extra, drawdown))

print("\n===== CLEAN TARGET SCIENCE =====")
print("Samples:", len(samples))
