import re

f = "option_bot/archive/2026-05-22/paper_live.log"

with open(f, encoding="utf-8", errors="ignore") as fp:
    lines = fp.readlines()

for i, line in enumerate(lines):

    if "💰 TARGET HIT" not in line:
        continue

    m = re.search(
        r'ENTRY=([0-9.]+).*EXIT=([0-9.]+)',
        line
    )

    if not m:
        continue

    exit_price = float(m.group(2))
    time_ = line[1:9]

    symbol = None

    for j in range(i, max(i - 30, 0), -1):

        if "ENTRY REGISTERED" in lines[j]:

            mm = re.search(
                r'ENTRY REGISTERED ([A-Z0-9]+)',
                lines[j]
            )

            if mm:
                symbol = mm.group(1)
                break

    if not symbol:
        continue

    best = exit_price
    best_line = ""

    future = lines[i:i+150]

    for z in future:

        if symbol not in z:
            continue

        pm = re.search(r'= ([0-9.]+)', z)

        if pm:
            premium = float(pm.group(1))

            if premium > best:
                best = premium
                best_line = z.strip()

    extra = round(best - exit_price, 2)

    print("=" * 60)
    print("TIME       :", time_)
    print("SYMBOL     :", symbol)
    print("EXIT       :", exit_price)
    print("BEST AFTER :", best)
    print("EXTRA MOVE :", extra)

    if best_line:
        print("BEST LINE  :", best_line)

    if extra >= 10:
        print("CONTINUATION = STRONG ✅")
    elif extra >= 5:
        print("CONTINUATION = MEDIUM ⚠️")
    else:
        print("CONTINUATION = WEAK ❌")

