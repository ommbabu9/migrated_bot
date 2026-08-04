import json
import os
import tempfile

CACHE_FILE = "/home/ubuntu/migrated_bot/option_bot/runtime/shared_cache/option_cache.json"


def save_cache(data):
    try:
        directory = os.path.dirname(CACHE_FILE)

        with tempfile.NamedTemporaryFile(
            "w",
            delete=False,
            dir=directory
        ) as tf:
            json.dump(data, tf)
            temp_name = tf.name

        os.replace(temp_name, CACHE_FILE)

    except Exception as e:
        print(f"[CACHE_WRITE_ERROR] {e}")


def load_cache():
    try:
        with open(CACHE_FILE, "r") as f:
            return json.load(f)

    except FileNotFoundError:
        print("[CACHE_READ] Cache file not found")
        return {}

    except json.JSONDecodeError as e:
        print(f"[CACHE_READ] Invalid JSON: {e}")
        return {}

    except Exception as e:
        print(f"[CACHE_READ_ERROR] {e}")
        return {}
