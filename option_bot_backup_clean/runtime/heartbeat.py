# option_bot/runtime/heartbeat.py
# HEARTBEAT LOGGER — BOT ALIVE STATUS
# Jai Jagannath 🙏

from datetime import datetime, time as dtime
from option_bot.utils.market_time import is_market_open

OPEN_START = dtime(9, 15)
WATCH_START = dtime(9, 45)
WATCH_END = dtime(10, 0)
AFTERNOON_START = dtime(13, 30)
AFTERNOON_END = dtime(14, 45)

def get_phase(now_t):
    if OPEN_START <= now_t < WATCH_START:
        return "OPENING_RANGE"
    if WATCH_START <= now_t <= WATCH_END:
        return "FAILED_MOVE_WATCH"
    if AFTERNOON_START <= now_t <= AFTERNOON_END:
        return "AFTERNOON_WATCH"
    return "IDLE"

def heartbeat(state: dict):
    """
    state can include:
    opening_high, opening_low, breakout_side
    """
    now = datetime.now()
    t = now.time()
    phase = get_phase(t)

    msg = (
        f"🫀 HEARTBEAT | {now.strftime('%H:%M:%S')} | "
        f"Market={'OPEN' if is_market_open() else 'CLOSED'} | "
        f"Phase={phase}"
    )

    oh = state.get("opening_high")
    ol = state.get("opening_low")
    bs = state.get("breakout_side")

    if oh is not None and ol is not None:
        msg += f" | OR=({oh:.1f}/{ol:.1f})"
    if bs:
        msg += f" | Breakout={bs}"

    print(msg, flush=True)
