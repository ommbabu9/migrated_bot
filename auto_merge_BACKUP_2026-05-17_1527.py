import re
import time

input_file = "option_bot/logs/logger.log"
output_file = "merged.txt"

pattern = re.compile(
    r"CANDLE\] O:(-?\d+\.?\d*) H:(-?\d+\.?\d*) L:(-?\d+\.?\d*) C:(-?\d+\.?\d*).*FLOW\] (-?\d+\.?\d*)"
)

seen = set()

while True:
    try:
        with open(input_file, "r") as f:
            lines = f.readlines()

        with open(output_file, "a") as out:
            for line in lines:

                if line in seen:
                    continue

                if pattern.search(line):
                    out.write(line)
                    out.flush()
                    seen.add(line)

        print("✅ merged updated")

    except Exception as e:
        print("ERROR:", e)

    time.sleep(5)
