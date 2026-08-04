# option_bot/risk/cooldown.py
# Cooldown after SL — No revenge trade (India style)

from datetime import datetime, timedelta

# ⏸ cooldown duration (minutes)
COOLDOWN_MINUTES = 15

_last_sl_time = None


def start_cooldown():
    global _last_sl_time
    _last_sl_time = datetime.now()
    print(f"⏸ COOLDOWN STARTED for {COOLDOWN_MINUTES} min")


def is_in_cooldown():
    if not _last_sl_time:
        return False

    if datetime.now() < _last_sl_time + timedelta(minutes=COOLDOWN_MINUTES):
        remaining = (_last_sl_time + timedelta(minutes=COOLDOWN_MINUTES)) - datetime.now()
        print(f"⏸ COOLDOWN ACTIVE — {remaining.seconds//60} min left")
        return True

    return False
