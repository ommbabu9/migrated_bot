# option_bot/risk/daily_trade_counter.py
# HARD DAILY TRADE LIMIT (INDIA STYLE)
# Jai Jagannath 🙏

import json
import os
from datetime import date

FILE = "option_bot/risk/daily_trade_count.json"


def _load():
    if not os.path.exists(FILE):
        return {"date": str(date.today()), "count": 0}

    with open(FILE) as f:
        data = json.load(f)

    # new day → reset
    if data.get("date") != str(date.today()):
        return {"date": str(date.today()), "count": 0}

    return data


def _save(data):
    os.makedirs(os.path.dirname(FILE), exist_ok=True)
    with open(FILE, "w") as f:
        json.dump(data, f, indent=2)


def increment_trade():
    data = _load()
    data["count"] += 1
    _save(data)
    return data["count"]


def get_trade_count():
    return _load()["count"]


def is_trade_limit_hit(limit):
    return get_trade_count() >= limit
