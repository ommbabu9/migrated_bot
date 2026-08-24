from option_bot.structure.swing_detector import SwingDetector
from option_bot.structure.structure_builder import StructureBuilder
from option_bot.structure.structure_classifier import StructureClassifier
from option_bot.structure.bos_detector import BOSDetector
from option_bot.structure.choch_detector import CHOCHDetector
from option_bot.structure.liquidity_detector import LiquidityDetector
from option_bot.structure.structure_state import StructureState
from option_bot.structure.liquidity_memory import LiquidityMemory
from option_bot.structure.liquidity_map import LiquidityMap
from option_bot.structure.order_block_engine import OrderBlockEngine
from option_bot.structure.market_intent_engine import MarketIntentEngine


class StructureEngine:

    def __init__(self, logger):
        self.log = logger

        self.swing = SwingDetector()
        self.builder = StructureBuilder()
        self.classifier = StructureClassifier()
        self.bos = BOSDetector()
        self.choch = CHOCHDetector()
        self.liquidity = LiquidityDetector()
        self.liquidity_memory = LiquidityMemory()
        self.liquidity_map = LiquidityMap()
        self.order_block = OrderBlockEngine()
        self.market_intent = MarketIntentEngine()

        self.state = StructureState()

    def update(self, candle):
        self.liquidity_memory.update()

        swing = self.swing.update(candle)

        built = self.builder.update(swing)

        classified = self.classifier.classify(built["swings"])

        # Builder is the single source of truth for trend/structure.
        classified["trend"] = built["trend"]
        classified["structure"] = built["structure"]

        bos = self.bos.detect(
            trend=classified["trend"],
            current_close=candle["close"],
            last_high=built["last_high"],
            last_low=built["last_low"],
        )

        choch = self.choch.detect(
            trend=classified["trend"],
            current_close=candle["close"],
            last_high=built["last_high"],
            last_low=built["last_low"],
        )

        liquidity = self.liquidity.detect(
            candle=candle,
            last_high=built["last_high"],
            last_low=built["last_low"],
        )

        order_block = self.order_block.detect(self.swing.candles)

        intent = self.market_intent.detect(
            trend=classified["trend"],
            bos=bos["bos"],
            bos_direction=bos["direction"],
            choch=choch["choch"],
            choch_direction=choch["direction"],
            liquidity=liquidity["liquidity"],
            liquidity_side=liquidity["side"],
            order_block=order_block,
        )

        if liquidity["liquidity"]:
            self.liquidity_memory.remember({
                "time": candle.get("time"),
                "side": liquidity["side"],
                "level": liquidity["level"],
                "direction": liquidity["direction"],
                "high": candle.get("high"),
                "low": candle.get("low"),
                "close": candle.get("close"),
            })

        self.state.latest_liquidity_event = self.liquidity_memory.latest()

        self.state.trend = classified["trend"]
        self.state.structure = classified["structure"]

        self.state.last_high = built["last_high"]
        self.state.last_low = built["last_low"]

        # Liquidity Map V1 (Observation Only)
        if built["last_high"] is not None:
            self.liquidity_map.add_above(
                level=built["last_high"],
                kind="SWING_HIGH",
                time=candle.get("time"),
            )

        if built["last_low"] is not None:
            self.liquidity_map.add_below(
                level=built["last_low"],
                kind="SWING_LOW",
                time=candle.get("time"),
            )

        self.state.bos = bos["bos"]
        self.state.bos_direction = bos["direction"]

        self.state.choch = choch["choch"]
        self.state.choch_direction = choch["direction"]

        self.state.liquidity = liquidity["liquidity"]
        self.state.liquidity_side = liquidity["side"]
        self.state.liquidity_level = liquidity["level"]
        self.state.liquidity_direction = liquidity["direction"]
        self.state.latest_order_block = order_block
        # Intent must reflect CURRENT structure events.
        # Do not carry a stale BOS/REVERSAL intent into later candles.
        if intent["intent"] != "NEUTRAL":
            self.state.market_intent = intent["intent"]
            self.state.strength = intent["strength"]
            self.state.intent_reason = intent["reason"]
        else:
            self.state.market_intent = "NEUTRAL"
            self.state.strength = 0
            self.state.intent_reason = []

        self.state.nearest_liquidity_above = self.liquidity_map.nearest_above(
            candle["close"]
        )

        self.state.nearest_liquidity_below = self.liquidity_map.nearest_below(
            candle["close"]
        )

        return self.state.snapshot()
