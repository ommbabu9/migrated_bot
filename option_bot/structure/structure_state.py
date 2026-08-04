"""
Shared Structure State
Used by all Structure V2 modules.
"""

class StructureState:

    def __init__(self):

        self.trend = "RANGE"
        self.structure = "UNKNOWN"

        self.last_high = None
        self.last_low = None

        self.bos = False
        self.bos_direction = None

        self.choch = False
        self.choch_direction = None

        self.liquidity = False
        self.liquidity_side = None
        self.liquidity_level = None
        self.liquidity_direction = None
        self.latest_liquidity_event = None
        self.latest_order_block = None
        self.market_intent = "NEUTRAL"
        self.intent_reason = []
        self.nearest_liquidity_above = None
        self.nearest_liquidity_below = None

        self.strength = 0

    def snapshot(self):

        return {
            "trend": self.trend,
            "structure": self.structure,
            "last_high": self.last_high,
            "last_low": self.last_low,
            "bos": self.bos,
            "bos_direction": self.bos_direction,
            "choch": self.choch,
            "choch_direction": self.choch_direction,
            "liquidity": self.liquidity,
            "liquidity_side": self.liquidity_side,
            "liquidity_level": self.liquidity_level,
            "liquidity_direction": self.liquidity_direction,
            "latest_liquidity_event": self.latest_liquidity_event,
            "latest_order_block": self.latest_order_block,
            "market_intent": self.market_intent,
            "intent_reason": self.intent_reason,
            "nearest_liquidity_above": self.nearest_liquidity_above,
            "nearest_liquidity_below": self.nearest_liquidity_below,
            "strength": self.strength,
        }
