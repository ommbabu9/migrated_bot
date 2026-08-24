from enum import Enum


class MiniState(Enum):
    IDLE = 0
    STRUCTURE = 1
    LIQUIDITY = 2
    WAIT_CONFIRM = 3


class MiniStateMachine:

    def __init__(self):
        self.state = MiniState.IDLE
        self.direction = None
        self.confirm_count = 0

    def reset(self):
        self.state = MiniState.IDLE
        self.direction = None
        self.confirm_count = 0

    def update(
        self,
        latest_bos,
        latest_bos_direction,
        latest_liquidity,
        latest_liquidity_side,
        latest_liquidity_event,
        candle
    ):

        # STEP-1 Structure
        if self.state == MiniState.IDLE:
            if latest_bos:
                self.direction = latest_bos_direction
                self.state = MiniState.STRUCTURE
                return "WAIT"

        # STEP-2 Liquidity (Main Board event)
        if self.state == MiniState.STRUCTURE:
            if (
                latest_liquidity_event
                and latest_liquidity_event.get("valid")
                and latest_liquidity_event.get("direction") == self.direction
            ):
                self.state = MiniState.WAIT_CONFIRM
                self.confirm_count = 0
                return "WAIT"

        # STEP-3 Confirmation (max 3 candles)
        if self.state == MiniState.WAIT_CONFIRM:
            self.confirm_count += 1

            if self.direction in ("UP", "BULLISH"):
                if candle["close"] > candle["open"]:
                    self.reset()
                    return "CE"

            if self.direction in ("DOWN", "BEARISH"):
                if candle["close"] < candle["open"]:
                    self.reset()
                    return "PE"

            if self.confirm_count >= 3:
                self.reset()
                return "REJECT"

            return "WAIT"

        return "WAIT"
