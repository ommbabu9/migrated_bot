import json
import os

FILE = "option_bot/logs/position_state.json"


def save_position(position):
    try:
        os.makedirs(os.path.dirname(FILE), exist_ok=True)
        with open(FILE, "w") as f:
            json.dump(position, f)
    except Exception as e:
        print("SAVE ERROR:", e)


def load_position():
    if not os.path.exists(FILE):
        return None

    try:
        with open(FILE, "r") as f:
            return json.load(f)
    except Exception as e:
        print("LOAD ERROR:", e)
        return None


def clear_position():
    if os.path.exists(FILE):
        os.remove(FILE)
