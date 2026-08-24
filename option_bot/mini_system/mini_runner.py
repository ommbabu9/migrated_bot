from option_bot.runtime import shared_state

class MiniRunner:

    def get_signal(self):
        sig = getattr(shared_state, "mini_signal", "WAIT")

        if sig in ("CE", "PE"):
            return {
                "direction": sig,
                "source": "MINI_SYSTEM"
            }

        return None
