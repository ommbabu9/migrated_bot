import re
from pathlib import Path

files = sorted(Path("option_bot/archive").glob("*/paper_live.log"))

cases = []

for file in files:
    try:
        lines = file.read_text(errors="ignore").splitlines()
    except:
        continue

    for i, line in enumerate(lines):

        if "[SELECT] SPOT=" not in line:
            continue

        spot_match = re.search(r"SPOT=([0-9.]+)", line)
        strike_match = re.search(r"STRIKE=([0-9]+)", line)
        symbol_match = re.search(r"SYMBOL=([^ |]+)", line)

        if not spot_match or not strike_match:
            continue

        entry_spot = float(spot_match.group(1))
        strike = int(strike_match.group(1))
        symbol = symbol_match.group(1) if symbol_match else "NA"

        max_move = 0
        last_spot = entry_spot

        for j in range(i + 1, min(i + 120, len(lines))):

            if "[SELECT] SPOT=" in lines[j]:
                m = re.search(r"SPOT=([0-9.]+)", lines[j])
                if m:
                    s = float(m.group(1))
                    move = abs(s - entry_spot)

                    if move > max_move:
                        max_move = move
                        last_spot = s

        if max_move >= 100:

            atm_shift = round(abs(last_spot - strike) / 50)

            cases.append({
                "date": file.parent.name,
                "spot": round(entry_spot, 2),
                "strike": strike,
                "final_spot": round(last_spot, 2),
                "move": round(max_move, 2),
                "atm_shift": atm_shift,
                "symbol": symbol
            })

print("\n===== 100+ MOVE CASES =====")

for x in cases:
    print(
        f"{x['date']} | "
        f"SPOT={x['spot']} | "
        f"STRIKE={x['strike']} | "
        f"FINAL={x['final_spot']} | "
        f"MOVE={x['move']} | "
        f"SHIFT={x['atm_shift']} strikes | "
        f"{x['symbol']}"
    )

print("\nTOTAL:", len(cases))
