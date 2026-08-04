#!/usr/bin/env python3

import json
from option_bot.token_manager import get_kite

kite = get_kite()

print("Downloading NFO instruments...")

data = kite.instruments("NFO")

with open(
    "option_bot/runtime/offline_cache/nfo_instruments.json",
    "w"
) as f:
    json.dump(data, f, default=str)

print(f"✅ Saved {len(data)} instruments")
