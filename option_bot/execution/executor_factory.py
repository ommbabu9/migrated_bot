# option_bot/execution/executor_factory.py
# SHARED EXECUTOR FACTORY
# Jai Jagannath 🙏

from option_bot.utils.mode import get_run_mode
from option_bot.execution.paper_executor import PaperExecutor

try:
    from option_bot.execution.live_executor import LiveExecutor
except ImportError:
    LiveExecutor = None


# =========================================
# 🔥 SHARED INSTANCE
# =========================================
_SHARED_EXECUTOR = None


def get_executor():

    global _SHARED_EXECUTOR

    # already created
    if _SHARED_EXECUTOR is not None:
        return _SHARED_EXECUTOR

    mode = get_run_mode()

    print(f"🔁 RUN MODE: {mode.upper()}")

    if mode == "live":

        if LiveExecutor is None:

            print(
                "❌ LiveExecutor missing "
                "— fallback PAPER"
            )

            _SHARED_EXECUTOR = PaperExecutor()

        else:

            _SHARED_EXECUTOR = LiveExecutor()

    else:

        _SHARED_EXECUTOR = PaperExecutor()

    return _SHARED_EXECUTOR
