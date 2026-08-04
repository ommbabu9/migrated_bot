# option_bot/execution/executor_factory.py
# EXECUTOR FACTORY — PAPER / LIVE
# Jai Jagannath 🙏

from option_bot.utils.mode import get_run_mode
from option_bot.execution.paper_executor import PaperExecutor

try:
    from option_bot.execution.live_executor import LiveExecutor
except ImportError:
    LiveExecutor = None


def get_executor():
    """
    Returns correct executor based on run mode.
    live  -> LiveExecutor (Zerodha)
    paper -> PaperExecutor
    """

    mode = get_run_mode()
    print(f"🔁 RUN MODE: {mode.upper()}")

    if mode == "live":
        if LiveExecutor is None:
            print("❌ LiveExecutor missing — falling back to PAPER mode")
            return PaperExecutor()
        return LiveExecutor()

    # default safe mode
    return PaperExecutor()
