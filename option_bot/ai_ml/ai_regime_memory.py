from collections import Counter
from pathlib import Path

log_file = Path("option_bot/logs/paper_live.log")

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

print("\n========== AI REGIME MEMORY ==========\n")

if not modes:

    print("NO REGIME DATA")

else:

    for mode, count in modes.items():

        print(f"{mode} → {count}")

    top = modes.most_common(1)[0]

    print(
        f"\nDOMINANT MARKET MODE : "
        f"{top[0]}"
    )

print("\n======================================\n")
