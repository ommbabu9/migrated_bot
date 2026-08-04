class MasterMode:

    def __init__(self, log):
        self.log = log

    def detect_mode(self, flow, momentum, trap):

        if abs(flow) < 1.5:
            return "NO_TRADE"

        if abs(flow) > 8 and momentum is not None:
            return "AGGRESSIVE"

        return "SAFE"

    def engine_control(self, mode):

        if mode == "NO_TRADE":
            return {"LABOUR": False, "GOLD": False, "BIG_PLAYER": False}

        if mode == "SAFE":
            return {"LABOUR": True, "GOLD": False, "BIG_PLAYER": False}

        if mode == "AGGRESSIVE":
            return {"LABOUR": True, "GOLD": True, "BIG_PLAYER": True}

    def allow_trade(self, mode, momentum):

        if mode == "NO_TRADE":
            return False

        if mode == "SAFE":
            return momentum is not None

        if mode == "AGGRESSIVE":
            return True

        return False
