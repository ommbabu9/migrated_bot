# option_bot/utils/mode.py
# DO NOT TOUCH CORE LOGIC
# Only reads external mode switch

MODE_FILE = "/home/ubuntu/secrets/mode.txt"

def get_run_mode():
    try:
        with open(MODE_FILE, "r") as f:
            mode = f.read().strip().lower()
            if mode not in ("paper", "live"):
                print("⚠ INVALID MODE, FALLING BACK TO PAPER")
                return "paper"
            return mode
    except FileNotFoundError:
        print("⚠ MODE FILE NOT FOUND, DEFAULT = PAPER")
        return "paper"
