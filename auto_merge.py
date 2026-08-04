import time
import os
from datetime import datetime

INPUT_FILE = f"option_bot/logs/combined_{datetime.now().date()}.csv"
OUTPUT_FILE = "merged.txt"

last_position = 0
last_time = None

print("🚀 SAFE AUTO MERGE STARTED")
print(f"📂 INPUT = {INPUT_FILE}")

while True:
    try:

        if not os.path.exists(INPUT_FILE):
            print("⏳ waiting csv...")
            time.sleep(2)
            continue

        with open(INPUT_FILE, "r") as f:

            # go only to unread part
            f.seek(last_position)

            new_lines = f.readlines()

            # remember pointer
            last_position = f.tell()

        if not new_lines:
            time.sleep(1)
            continue

        with open(OUTPUT_FILE, "a") as out:

            for line in new_lines:

                line = line.strip()

                if not line:
                    continue

                parts = line.split(",")

                if len(parts) != 6:
                    print(f"⚠️ bad row skipped: {line}")
                    continue

                try:
                    tm, o, h, l, c, flow = parts

                    # duplicate minute protection
                    if tm == last_time:
                        print(f"🚫 DUP MINUTE BLOCKED {tm}")
                        continue

                    o = float(o)
                    h = float(h)
                    l = float(l)
                    c = float(c)
                    flow = float(flow)

                    formatted = (
                        f"[{tm}] [CANDLE] "
                        f"O:{o:.2f} "
                        f"H:{h:.2f} "
                        f"L:{l:.2f} "
                        f"C:{c:.2f} "
                        f"[FLOW] {flow}\n"
                    )

                    out.write(formatted)
                    out.flush()

                    last_time = tm

                    print(
                        f"✅ {tm} "
                        f"C={c:.2f} "
                        f"FLOW={flow:.2f}"
                    )

                except Exception as e:
                    print("⚠️ parse fail:", e)

    except Exception as e:
        print("❌ MERGE ERROR:", e)

    time.sleep(1)

