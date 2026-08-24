# ==========================================
import option_bot.runtime.shared_state as shared_state
from option_bot.mini_system.mini_state_machine import MiniStateMachine
from option_bot.brain.flow_v2 import FlowV2
from option_bot.ai_ml.option_chain_confirmation import OptionChainConfirmation
from option_bot.runtime.shared_state import get_memory_summary, get_pcr_trend, get_oi_trend, get_option_chain_score
# 🧠 ADAPTIVE BRAIN CONTROLLER (HYBRID)
# TREND + RANGE + FLOW ADAPTIVE
# ==========================================

class BrainController:

    def __init__(self, log):

        self.log = log

        self.flow_history = []
        self.close_history = []

        self.cooldown = 0
        self.flow_v2 = FlowV2()
        self.last_signal = None

        self.option_chain = OptionChainConfirmation()
        self.mini = MiniStateMachine()


    def on_candle(self, candle, flow):

        self.log(
            "DOCTOR",
            f"ENTER cooldown={self.cooldown} close_hist={len(self.close_history)} flow_hist={len(self.flow_history)} flow={flow}"
        )

        close = candle["close"]

        # =====================================
        # COOLDOWN
        # =====================================
        if self.cooldown > 0:
            self.cooldown -= 1
            return None

        # =====================================
        # STORE CLOSE
        # =====================================
        self.close_history.append(close)

        if len(self.close_history) > 7:
            self.close_history.pop(0)

        if len(self.close_history) < 5:
            return None

        # =====================================
        # STORE FLOW
        # =====================================
        self.flow_history.append(flow)

        if len(self.flow_history) > 5:
            self.flow_history.pop(0)

        if len(self.flow_history) < 5:
            return None


        avg_flow = sum(self.flow_history) / len(self.flow_history)

        flow_v2 = self.flow_v2.calculate(candle, flow)

        self.log(
            "FLOW_V2",
            f"V1={flow:.2f} V2={flow_v2:.2f}"
        )


        # =====================================
        # OPTION CHAIN MEMORY
        # =====================================
        memory = get_memory_summary(10)
        last = shared_state.option_chain_memory[-1]['time'] if shared_state.option_chain_memory else 'EMPTY'
        print(f"[DEBUG_BRAIN] ID={id(shared_state.option_chain_memory)} LEN={len(shared_state.option_chain_memory)} LAST={last}")

        board = shared_state.get_market_intelligence()
        market_intent = board.get("market_intent", "NEUTRAL")
        structure_strength = board.get("structure_strength", 0)
        intent_reason = board.get("intent_reason", [])

        # =====================================
        # TACTICAL S/R -> HUNTER INPUT
        # =====================================
        # Macro S/R remains untouched.
        # Tactical S/R is only an additional Hunter input.
        oc_analysis_wrapper = getattr(
            shared_state,
            "last_option_chain_analysis",
            None
        )

        oc_analysis = (
            oc_analysis_wrapper.get("analysis", oc_analysis_wrapper)
            if isinstance(oc_analysis_wrapper, dict)
            else {}
        )

        hunter_support = oc_analysis.get(
            "tactical_support",
            board.get("support")
        )

        hunter_resistance = oc_analysis.get(
            "tactical_resistance",
            board.get("resistance")
        )

        hunter_dist_to_support = oc_analysis.get(
            "dist_to_support"
        )

        hunter_dist_to_resistance = oc_analysis.get(
            "dist_to_resistance"
        )

        self.log(
            "HUNTER_SR_INPUT",
            f"S={hunter_support} | "
            f"R={hunter_resistance} | "
            f"DIST_S={hunter_dist_to_support} | "
            f"DIST_R={hunter_dist_to_resistance}"
        )

        self.log(
            "MARKET_INTENT",
            f"INTENT={market_intent} "
            f"STRENGTH={structure_strength} "
            f"REASON={intent_reason}"
        )

        pcr_trend = get_pcr_trend()
        oi_trend = get_oi_trend()
        oc_score = get_option_chain_score()
        self.log("TRACE_OC", f"OC_SCORE={oc_score}")

        # =====================================
        # TREND DETECTION
        # =====================================
        up_count = 0
        down_count = 0

        for i in range(1, len(self.close_history)):

            if self.close_history[i] > self.close_history[i - 1]:
                up_count += 1

            elif self.close_history[i] < self.close_history[i - 1]:
                down_count += 1

        if up_count >= 3 and avg_flow > 0:
           trend = "UP"

        elif down_count >= 3 and avg_flow < 0:
             trend = "DOWN"

        else:
             trend = "RANGE"

        # =====================================
        # CANONICAL NIFTY STRUCTURE TRUTH
        # =====================================
        # StructureEngine is the single source of truth
        # for NIFTY market structure.
        #
        # IMPORTANT:
        # UP, DOWN and RANGE are all valid structure states.
        # Do NOT fall back to Brain's price/flow-derived trend
        # when StructureEngine reports RANGE.
        #
        # This prevents:
        #     STRUCTURE=RANGE -> ACTIVE=UP/DOWN
        #
        # Canonical source:
        #     shared_state.latest_structure_trend
        # =====================================
        structure_trend = getattr(
            shared_state,
            "latest_structure_trend",
            "RANGE"
        )

        if structure_trend in ("UP", "DOWN", "RANGE"):
            trend = structure_trend

        latest_bos = getattr(shared_state, "latest_bos", False)
        latest_bos_direction = getattr(shared_state, "latest_bos_direction", None)

        latest_choch = getattr(shared_state, "latest_choch", False)
        latest_choch_direction = getattr(shared_state, "latest_choch_direction", None)

        # EARLY HUNTER — LIQUIDITY EYES
        # Observation only. Does not create/upgrade/bypass a signal.
        latest_liquidity = getattr(shared_state, "latest_liquidity", False)
        latest_liquidity_side = getattr(
            shared_state,
            "latest_liquidity_side",
            None
        )

        latest_liquidity_event = getattr(
            shared_state,
            "latest_liquidity_event",
            None,
        )

        # =====================================
        # EARLY HUNTER — CONFIRMED LIQUIDITY MEMORY
        # =====================================
        # Current liquidity can disappear on the next candle.
        # Preserve the most recent confirmed sweep for Hunter.
        # This does NOT create a signal by itself.
        confirmed_liq_side = getattr(
            shared_state,
            "last_confirmed_liquidity_side",
            None,
        )
        confirmed_liq_direction = getattr(
            shared_state,
            "last_confirmed_liquidity_direction",
            None,
        )
        confirmed_liq_level = getattr(
            shared_state,
            "last_confirmed_liquidity_level",
            None,
        )
        confirmed_liq_time = getattr(
            shared_state,
            "last_confirmed_liquidity_time",
            None,
        )

        # Prefer current liquidity when available; otherwise use
        # the last confirmed liquidity memory.
        hunter_liquidity_side = (
            latest_liquidity_side
            if latest_liquidity and latest_liquidity_side
            else confirmed_liq_side
        )

        hunter_liquidity_direction = (
            getattr(
                shared_state,
                "latest_liquidity_direction",
                None,
            )
            if latest_liquidity
            else confirmed_liq_direction
        )

        self.log(
            "HUNTER_LIQ_MEMORY",
            f"CURRENT={latest_liquidity_side} | "
            f"CONFIRMED={confirmed_liq_side} | "
            f"DIR={hunter_liquidity_direction} | "
            f"LEVEL={confirmed_liq_level} | "
            f"TIME={confirmed_liq_time}"
        )

        self.log(
            "INTENT_COMPARE",
            f"INTENT={market_intent} | "
            f"BOS={latest_bos_direction} | "
            f"CHOCH={latest_choch_direction} | "
            f"LIQ={latest_liquidity_side}"
        )

        nearest_liquidity_above = getattr(
            shared_state,
            "nearest_liquidity_above",
            None,
        )

        nearest_liquidity_below = getattr(
            shared_state,
            "nearest_liquidity_below",
            None,
        )

        latest_order_block = getattr(
            shared_state,
            "latest_order_block",
            None,
        )

        latest_choc = getattr(shared_state, "latest_choc", False)
        latest_choc_direction = getattr(shared_state, "latest_choc_direction", None)

        self.log(
            "STRUCTURE",
            f"BOS={latest_bos} BOS_DIR={latest_bos_direction} "
            f"CHOCH={latest_choch} CHOCH_DIR={latest_choch_direction} "
            f"LIQ={latest_liquidity} LIQ_SIDE={latest_liquidity_side} "
            f"EVENT={latest_liquidity_event} "
            f"ABOVE={nearest_liquidity_above} "
            f"BELOW={nearest_liquidity_below}"
        )

        self.log(
            "STRUCTURE",
            f"TREND={structure_trend} ACTIVE={trend}"
        )


        self.log(
            "ORDER_BLOCK",
            f"OB={latest_order_block}"
        )


        # =====================================
        # ORDER BLOCK INTELLIGENCE
        # (temporarily disabled - signal not initialized yet)
        # =====================================
        order_block_bonus = 0

        # Order Block bonus is calculated after signal is known.

        # =====================================
        # LIQUIDITY INTELLIGENCE V3
        # =====================================
        liquidity_bonus = 0

        if latest_liquidity_event and latest_liquidity_event.get("valid"):
            direction = latest_liquidity_event.get("direction")

            # Bullish sweep against downtrend -> reversal hint
            if direction == "BULLISH" and trend == "DOWN":
                liquidity_bonus = 10

            # Bearish sweep against uptrend -> reversal hint
            elif direction == "BEARISH" and trend == "UP":
                liquidity_bonus = 10

            # Sweep in same direction as trend -> weaker information
            elif direction == "BULLISH":
                liquidity_bonus = 3

            elif direction == "BEARISH":
                liquidity_bonus = -3

        self.log(
            "LIQUIDITY_AI",
            f"BONUS={liquidity_bonus} EVENT={latest_liquidity_event}"
        )


        # =====================================
        # LIQUIDITY + CHOCH CONFLUENCE
        # =====================================
        if (
            latest_liquidity_event
            and latest_liquidity_event.get("valid")
            and latest_choch
        ):
            if (
                latest_liquidity_event.get("direction") == "BULLISH"
                and latest_choch_direction == "BULLISH"
            ):
                liquidity_bonus += 5

            elif (
                latest_liquidity_event.get("direction") == "BEARISH"
                and latest_choch_direction == "BEARISH"
            ):
                liquidity_bonus += 5

        self.log(
            "CONFLUENCE",
            f"LIQ_BONUS={liquidity_bonus} CHOCH={latest_choch_direction}"
        )


        # =====================================
        # LIQUIDITY + BOS CONFLUENCE
        # =====================================
        if (
            latest_liquidity_event
            and latest_liquidity_event.get("valid")
            and latest_bos
        ):
            if (
                latest_liquidity_event.get("direction") == "BULLISH"
                and latest_bos_direction == "BULLISH"
            ):
                liquidity_bonus += 5

            elif (
                latest_liquidity_event.get("direction") == "BEARISH"
                and latest_bos_direction == "BEARISH"
            ):
                liquidity_bonus += 5

        self.log(
            "BOS_CONFLUENCE",
            f"LIQ_BONUS={liquidity_bonus} BOS={latest_bos_direction}"
        )


        # =====================================
        # DISTANCE TO NEAREST LIQUIDITY
        # =====================================
        liquidity_distance_bonus = 0

        if nearest_liquidity_above:
            dist = abs(close - nearest_liquidity_above["level"])
            if dist <= 5:
                liquidity_distance_bonus += 3

        if nearest_liquidity_below:
            dist = abs(close - nearest_liquidity_below["level"])
            if dist <= 5:
                liquidity_distance_bonus += 3

        liquidity_bonus += liquidity_distance_bonus

        self.log(
            "LIQ_DISTANCE",
            f"DIST_BONUS={liquidity_distance_bonus} TOTAL={liquidity_bonus}"
        )




        # =====================================
        # ZONE DETECTION
        # =====================================
        recent_high = max(self.close_history)
        recent_low = min(self.close_history)

        if close >= recent_high - 7:
            zone = "HIGH"

        elif close <= recent_low + 7:
            zone = "LOW"

        else:
            zone = "MID"

        # =====================================
        # VOLATILITY
        # =====================================
        candle_range = candle["high"] - candle["low"]

        if candle_range >= 18:
            volatility = "HIGH"

        elif candle_range <= 7:
            volatility = "LOW"

        else:
            volatility = "NORMAL"

        # =====================================
        # MARKET MODE DETECTOR
        # =====================================

        market_mode = "ROTATIONAL"

        # =====================================
        # MARKET MODE V2
        # Trend + Flow first, Volatility second
        # =====================================

        if trend in ("UP", "DOWN"):

            if abs(avg_flow) >= 6.0:

                if volatility == "HIGH":
                    market_mode = "EXPLOSIVE"
                else:
                    market_mode = "TRENDING"

            elif abs(avg_flow) >= 3.0:
                market_mode = "TRENDING"

            else:
                market_mode = "BALANCED"

        else:

            if volatility == "LOW":
                market_mode = "SIDEWAYS"

            elif volatility == "HIGH":
                market_mode = "TRAP_HEAVY"

            else:
                market_mode = "CHOP"

        # =====================================
        # CONFIDENCE SCORE
        # =====================================

        confidence = 20

        # TREND QUALITY
        if trend in ("UP", "DOWN"):
            confidence += 20

        # FLOW QUALITY (Average = stability)
        if abs(avg_flow) >= 3.0:
            confidence += 20

        if abs(avg_flow) >= 6.0:
            confidence += 10

        # CURRENT FLOW QUALITY (Momentum)
        if abs(flow) >= 5.0:
            confidence += 10

        if abs(flow) >= 8.0:
            confidence += 10

        # VOLATILITY QUALITY
        if volatility == "HIGH":
            confidence += 20

        elif volatility == "NORMAL":
            confidence += 10

        # MARKET MODE QUALITY
        if market_mode == "EXPLOSIVE":
            confidence += 20

        elif market_mode == "TRENDING":
            confidence += 10

        # CAP
        if confidence > 100:
            confidence = 100

        # =====================================
        # PHASE-0 : SINGLE CONFIDENCE PIPELINE
        # =====================================
        raw_confidence = confidence
        final_confidence = raw_confidence

        # =====================================
        # DEBUG
        # =====================================

        self.log(
            "DEBUG",
            f"conf={confidence}% "
            f"mode={market_mode} "
            f"zone={zone} "
            f"trend={trend} "
            f"flow={flow:.2f} "
            f"avg={avg_flow:.2f} "
            f"vol={volatility}"
        )

        # =====================================
        # BLOCK DEAD MARKET
        # Allow strong structure-based intents even in low volatility.
        # =====================================

        if (
            volatility == "LOW"
            and market_intent == "NEUTRAL"
        ):
            self.log(
                "FILTER",
                f"🚫 LOW VOLATILITY | INTENT={market_intent}"
            )
            return None

        signal = None

        ce_trend = trend == "UP"
        ce_zone = zone == "HIGH"
        ce_flow = flow > 5
        ce_avg = True
        ce_close = close > self.close_history[-2]

        pe_trend = trend == "DOWN"
        pe_zone = zone == "LOW"
        pe_flow = flow < -5
        pe_avg = True
        pe_close = close < self.close_history[-2]

        print(
            f"[DIRECT_CHECK] "
            f"CE T={ce_trend} Z={ce_zone} F={ce_flow} A={ce_avg} C={ce_close} | "
            f"PE T={pe_trend} Z={pe_zone} F={pe_flow} A={pe_avg} C={pe_close}"
        )

        # =====================================
        # 🔄 ALWAYS UPDATE LIVE FLOW
        shared_state.latest_flow = flow
        shared_state.latest_trend = trend
        shared_state.latest_zone = zone
        shared_state.latest_market_mode = market_mode
        shared_state.latest_confidence = final_confidence

        shared_state.update_market_intelligence(
            flow=flow,
            trend=trend,
            zone=zone,
            market_mode=market_mode,
            confidence=final_confidence
        )

        self.log(
            "FORENSIC_STATE_WRITE",
            f"FLOW={flow:.2f} | "
            f"TREND={trend} | "
            f"ZONE={zone} | "
            f"MODE={market_mode} | "
            f"CONF={final_confidence}"
        )
        # =====================================
        # AI CONFIDENCE FUSION (LOG ONLY)
        # =====================================
        ai_bonus = 0
        confirmation_bonus = 0

        if oc_score >= 60:
            confirmation_bonus = 5
        elif oc_score <= -60:
            confirmation_bonus = -5

        if oc_score >= 25:
            ai_bonus += 5
        elif oc_score <= -25:
            ai_bonus -= 5

        fused_conf = max(
            0,
            min(
                100,
                final_confidence
                + ai_bonus
                + confirmation_bonus
                + liquidity_bonus
                + order_block_bonus
            )
        )

        effective_final = fused_conf
        final_confidence = effective_final
        self.log(
            "AI_FUSION",
            f"RAW={raw_confidence} | "
            f"AI={ai_bonus:+d} | "
            f"OC_BONUS={confirmation_bonus:+d} | "
            f"EFFECTIVE={effective_final} | "
            f"OC_SCORE={oc_score}"
        )

        # CONF_PIPELINE moved after OC_V4 (Commit-1B.3C)

        import option_bot.runtime.shared_state as ss
        self.log(
            "OC_DEBUG",
            f"MODULE={id(ss)} LIST={id(ss.option_chain_memory)} LEN={len(ss.option_chain_memory)}"
        )

        self.log(
            "OPTION_MEMORY",
            f"MEMORY={memory} | "
            f"PCR_TREND={pcr_trend} | "
            f"OI_TREND={oi_trend} | "
            f"OC_SCORE={oc_score}"
        )

        # =====================================


        # =====================================
        # 🎯 EARLY HUNTER — PRE-MODE REVERSAL EYES
        # =====================================
        # NIFTY liquidity/price reversal gets first observation rights.
        # Old market-mode blocks remain authoritative for NORMAL trades.

        early_hunter_pre_ce = (
            (
                latest_liquidity
                and latest_liquidity_side == "DOWN"
            )
            or (
                trend == "DOWN"
                and latest_choch
                and latest_choch_direction == "BULLISH"
            )
        ) and flow > 0

        early_hunter_pre_pe = (
            (
                latest_liquidity
                and latest_liquidity_side == "UP"
            )
            or (
                trend == "UP"
                and latest_choch
                and latest_choch_direction == "BEARISH"
            )
        ) and flow < 0

        early_hunter_pre_probe = (
            early_hunter_pre_ce
            or early_hunter_pre_pe
        )

        # =====================================
        # 🚫 MARKET MODE FILTER
        # =====================================

        if (
            market_mode in ("SIDEWAYS", "CHOP", "TRAP_HEAVY")
            and not early_hunter_pre_probe
        ):

            self.log(
                "FILTER",
                f"🚫 SKIP MARKET MODE = {market_mode}"
            )

            return None

        if (
            market_mode in ("SIDEWAYS", "CHOP", "TRAP_HEAVY")
            and early_hunter_pre_probe
        ):
            self.log(
                "EARLY_HUNTER",
                f"🎯 MODE GATE OPEN FOR REVERSAL PROBE | "
                f"MODE={market_mode} | "
                f"LIQ_SIDE={latest_liquidity_side} | "
                f"FLOW={flow:.2f}"
            )

        # =====================================
        # 🧠 GOLD FILTER — BALANCED TRAP BLOCK
        # =====================================

        if (
            market_mode == "BALANCED"
            and trend == "UP"
            and zone == "HIGH"
            and flow >= 14
        ):

            self.log(
                "FILTER",
                f"🚫 SKIP BALANCED HIGH-UP TRAP | FLOW={flow:.2f}"
            )

            return None

        # =====================================
        # 🎯 EARLY HUNTER — REVERSAL PROBE
        # =====================================
        # Primary truth = NIFTY price/structure.
        #
        # Goal:
        # Probe a possible bottom/top BEFORE the new trend becomes
        # fully obvious.
        #
        # CE probe:
        # downside liquidity sweep + NIFTY price turns upward +
        # flow turns positive.
        #
        # PE probe:
        # upside liquidity sweep + NIFTY price turns downward +
        # flow turns negative.
        #
        # NORMAL continuation logic below remains untouched.

        EARLY_ENTRY_ENABLED = True
        early_signal_generated = False

        intent_ce = market_intent == "REVERSAL_UP"
        intent_pe = market_intent == "REVERSAL_DOWN"
        intent_ce_cont = market_intent == "CONTINUATION_UP"
        intent_pe_cont = market_intent == "CONTINUATION_DOWN"

        early_ce_trigger = (
            EARLY_ENTRY_ENABLED
            and (
                (
                    hunter_liquidity_side in ("LOW", "DOWN", "BELOW", "SELL")
                )
                or (
                    trend == "DOWN"
                    and latest_choch
                    and latest_choch_direction == "BULLISH"
                )
            )
            # EARLY HUNTER QUICK TURN:
            # Do not wait for a full previous-close confirmation.
            # Liquidity/CHOCH gives location; first positive flow gives the probe.
            and flow > 0
        )

        early_pe_trigger = (
            EARLY_ENTRY_ENABLED
            and (
                (
                    hunter_liquidity_side in ("HIGH", "UP", "ABOVE", "BUY")
                )
                or (
                    trend == "UP"
                    and latest_choch
                    and latest_choch_direction == "BEARISH"
                )
            )
            # EARLY HUNTER QUICK TURN:
            # Do not wait for a full previous-close confirmation.
            # Liquidity/CHOCH gives location; first negative flow gives the probe.
            and flow < 0
        )

        # =====================================
        # 🎯 HUNTER S/R CONFLUENCE
        # =====================================
        # S/R does NOT create an entry by itself.
        # It only strengthens an already-qualified Early Hunter probe.
        hunter_sr_bonus = 0
        hunter_sr_side = "NONE"

        try:
            if (
                hunter_support is not None
                and hunter_dist_to_support is not None
                and float(hunter_dist_to_support) >= 0
            ):
                if float(hunter_dist_to_support) <= 25:
                    hunter_support_bonus = 10
                elif float(hunter_dist_to_support) <= 50:
                    hunter_support_bonus = 5
                else:
                    hunter_support_bonus = 0
            else:
                hunter_support_bonus = 0

            if (
                hunter_resistance is not None
                and hunter_dist_to_resistance is not None
                and float(hunter_dist_to_resistance) >= 0
            ):
                if float(hunter_dist_to_resistance) <= 25:
                    hunter_resistance_bonus = 10
                elif float(hunter_dist_to_resistance) <= 50:
                    hunter_resistance_bonus = 5
                else:
                    hunter_resistance_bonus = 0
            else:
                hunter_resistance_bonus = 0

        except (TypeError, ValueError):
            hunter_support_bonus = 0
            hunter_resistance_bonus = 0

        if early_ce_trigger:
            signal = "CE"
            early_signal_generated = True
            hunter_sr_bonus = hunter_support_bonus
            hunter_sr_side = "SUPPORT"

            final_confidence = min(
                100,
                final_confidence + hunter_sr_bonus
            )

            self.log(
                "HUNTER_SR_SCORE",
                f"SIDE=CE | S={hunter_support} | "
                f"DIST_S={hunter_dist_to_support} | "
                f"BONUS={hunter_sr_bonus} | "
                f"FINAL={final_confidence}"
            )

            self.log(
                "EARLY_HUNTER",
                f"🎯 EARLY BOTTOM PROBE -> CE | "
                f"TREND={trend} | "
                f"STRUCTURE={structure_trend} | "
                f"LIQ_SIDE={latest_liquidity_side} | "
                f"FLOW={flow:.2f} | "
                f"AVG={avg_flow:.2f} | "
                f"CLOSE={close}"
            )

        elif early_pe_trigger:
            signal = "PE"
            early_signal_generated = True
            hunter_sr_bonus = hunter_resistance_bonus
            hunter_sr_side = "RESISTANCE"

            final_confidence = min(
                100,
                final_confidence + hunter_sr_bonus
            )

            self.log(
                "HUNTER_SR_SCORE",
                f"SIDE=PE | R={hunter_resistance} | "
                f"DIST_R={hunter_dist_to_resistance} | "
                f"BONUS={hunter_sr_bonus} | "
                f"FINAL={final_confidence}"
            )

            self.log(
                "EARLY_HUNTER",
                f"🎯 EARLY TOP PROBE -> PE | "
                f"TREND={trend} | "
                f"STRUCTURE={structure_trend} | "
                f"LIQ_SIDE={latest_liquidity_side} | "
                f"FLOW={flow:.2f} | "
                f"AVG={avg_flow:.2f} | "
                f"CLOSE={close}"
            )

        # =====================================
        # 🚀 NORMAL TREND CONTINUATION LOGIC
        # =====================================

        # CE CONTINUATION
        elif (
            (trend == "UP" and intent_ce_cont)

            and flow > 5
            
            and close > self.close_history[-2]
        ):
            signal = "CE"

        # PE CONTINUATION
        elif (
            (trend == "DOWN" and intent_pe_cont)

            and flow < -5
            
            and close < self.close_history[-2]
        ):
            signal = "PE"

        # =====================================
        # 🔄 RANGE REVERSAL LOGIC
        # =====================================

        # LOW REVERSAL BUY
        elif (
            trend == "RANGE"
            and zone == "LOW"
            and flow > 5
            and close > self.close_history[-2]
        ):
            signal = "CE"

        # HIGH REVERSAL SELL
        elif (
            trend == "RANGE"
            and zone == "HIGH"
            and flow < -5
            and close < self.close_history[-2]
        ):
            signal = "PE"


        mini_signal = self.mini.update(
            latest_bos=latest_bos,
            latest_bos_direction=latest_bos_direction,
            latest_liquidity=latest_liquidity,
            latest_liquidity_side=latest_liquidity_side,
            latest_liquidity_event=latest_liquidity_event,
            candle=candle,
        )

        shared_state.mini_signal = mini_signal
        shared_state.mini_state = self.mini.state.name
        shared_state.mini_direction = self.mini.direction


        self.log(
            "MINI_SYSTEM",
            f"RESULT={mini_signal} | "
            f"STATE={self.mini.state.name} | "
            f"DIR={self.mini.direction} | "
            f"BOS={latest_bos_direction} | "
            f"LIQ={latest_liquidity_side} | "
            f"TIME={candle.get('time', candle.get('datetime', 'NA'))}"
        )

        self.log(
            "SIGNAL_TRACE",
            f"SIGNAL={signal} | "
            f"TREND={trend} | "
            f"ZONE={zone} | "
            f"FLOW={flow:.2f} | "
            f"AVG={avg_flow:.2f} | "
            f"EARLY_CE={early_ce_trigger} | "
            f"EARLY_PE={early_pe_trigger} | "
            f"SCOUT={early_signal_generated} | "
            f"MODE={market_mode} | "
            f"LIQ={latest_liquidity} | "
            f"LIQ_SIDE={latest_liquidity_side} | "
            f"CHOCH={latest_choch} | "
            f"CHOCH_DIR={latest_choch_direction}"
        )

        self.log(
            "DOCTOR",
            f"SIGNAL={signal} trend={trend} zone={zone} flow={flow:.2f} avg={avg_flow:.2f}"
        )

        # =====================================
        # SAME SIGNAL BLOCK
        # =====================================

        if self.cooldown > 0:
            self.cooldown -= 1

        if (
            signal is not None
            and signal == self.last_signal
            and self.cooldown > 0
            and not early_signal_generated
        ):
            self.log("DOCTOR","BLOCKED: SAME_SIGNAL")
            return None

        if (
            signal is not None
            and signal == self.last_signal
            and self.cooldown > 0
            and early_signal_generated
        ):
            self.log(
                "EARLY_HUNTER",
                f"🎯 RE-PROBE ALLOWED | "
                f"DIR={signal} | "
                f"OLD_COOLDOWN={self.cooldown}"
            )

        # =====================================
        # FINAL SIGNAL
        # =====================================

        scout_entry = early_signal_generated

        if signal:

            # =====================================
            # ORDER BLOCK AI
            # =====================================
            order_block_bonus = 0

            if latest_order_block and latest_order_block.get("valid"):

                ob_type = latest_order_block.get("type")

                if signal == "CE" and ob_type == "BULLISH":
                    order_block_bonus = 5

                elif signal == "PE" and ob_type == "BEARISH":
                    order_block_bonus = 5

                else:
                    order_block_bonus = -5

                self.log(
                    "ORDER_BLOCK_AI",
                    f"TYPE={ob_type} BONUS={order_block_bonus}"
                )

            # =====================================
            # ⚡ EARLY ENTRY QUALIFICATION
            # =====================================
            # Brain-owned master switch.
            # EARLY is identified BEFORE downstream quality gates.
            # Market-mode safety above remains untouched.
            EARLY_ENTRY_ENABLED = True

            early_structure_entry = (
                market_mode in ("BALANCED", "TRENDING", "EXPLOSIVE")
                and (
                    (
                        signal == "CE"
                        and trend == "UP"
                        and flow > 5
                        
                        and latest_bos
                        and latest_bos_direction in ("UP", "BULLISH")
                    )
                    or
                    (
                        signal == "PE"
                        and trend == "DOWN"
                        and flow < -5
                        
                        and latest_bos
                        and latest_bos_direction in ("DOWN", "BEARISH")
                    )
                )
            )

            # EARLY HUNTER QUALIFICATION
            # Scout signal alone must not bypass downstream quality gates.
            # NIFTY structure remains the primary truth.
            # Require structure-aligned confirmation before treating the
            # probe as a qualified early entry.
            early_entry_qualified = (
                scout_entry
                and (
                    (
                        signal == "CE"
                        and (
                            (
                                latest_bos
                                and latest_bos_direction in ("UP", "BULLISH")
                            )
                            or (
                                latest_choch
                                and latest_choch_direction == "BULLISH"
                            )
                        )
                        and flow > 0
                    )
                    or
                    (
                        signal == "PE"
                        and (
                            (
                                latest_bos
                                and latest_bos_direction in ("DOWN", "BEARISH")
                            )
                            or (
                                latest_choch
                                and latest_choch_direction == "BEARISH"
                            )
                        )
                        and flow < 0
                    )
                )
            )

            if early_entry_qualified:
                self.log(
                    "EARLY_ENTRY",
                    f"⚡ EARLY STAMP CREATED | {signal} | "
                    f"MODE={market_mode} | "
                    f"TREND={trend} | "
                    f"BOS={latest_bos_direction} | "
                    f"FLOW={flow:.2f} | "
                    f"AVG={avg_flow:.2f} | "
                    f"CONF={final_confidence}"
                )

            # =====================================
            # OPTION CHAIN V4 ADVISORY LAYER
            # =====================================

            analysis = getattr(shared_state, "last_option_chain_analysis", None)

            confirmation = {
                "score": 0,
                "trade_permission": {"CE": "ALLOW", "PE": "ALLOW"},
                "confidence_bonus": 0,
            }

            if analysis:

                # last_option_chain_analysis may be a wrapper:
                # {"spot": ..., "center": ..., "rows": ..., "analysis": {...}}
                # Pass the actual institutional analysis payload to OC V4.
                oc_payload = analysis.get("analysis", analysis)
                confirmation = self.option_chain.confirm(oc_payload)

                confirmation_bonus = confirmation["confidence_bonus"]

                final_confidence = max(
                    0,
                    min(100, final_confidence + confirmation_bonus)
                )
                self.log(
                    "OC_V4",
                    f"SCORE={confirmation['score']} | "
                    f"DIR={confirmation['direction']} | "
                    f"AGE={confirmation['age_mode']} | "
                    f"BONUS={confirmation['confidence_bonus']} | "
                    f"STATE={confirmation['trade_permission'].get(signal, 'ALLOW')}"
                )

                state = confirmation["trade_permission"].get(signal, "ALLOW")

                if state == "BLOCK":
                    if early_entry_qualified:
                        self.log(
                            "EARLY_ENTRY",
                            f"⚡ OC GATE OPEN FOR EARLY | {signal} | "
                            f"OC_SCORE={confirmation['score']} | "
                            f"STATE={state} | "
                            f"STAMP=EARLY"
                        )

                    else:
                        self.log(
                            "FILTER",
                            f"🚫 OPTION CHAIN BLOCK ({signal}) | Score={confirmation['score']}"
                        )
                        self.log("DOCTOR", "BLOCKED: OPTION_CHAIN")
                        self.log("GATE_TRACE","GATE=OPTION_CHAIN")
                        return None

                elif state == "CAUTION":

                    self.log(
                        "OC_WARN",
                        f"⚠️ Advisory CAUTION ({signal}) | Confidence Reduced"
                    )


            self.log(
                "CONF_PIPELINE",
                f"RAW={raw_confidence} | "
                f"AI={ai_bonus:+d} | "
                f"OC={confirmation_bonus:+d} | "
                f"FINAL={final_confidence} | "
                f"MODE={market_mode}"
            )

            # =====================================
            # 🧠 STORY ENGINE / MARKET MEMORY
            # =====================================

            story_flags = []

            # market memory
            if not hasattr(self, "market_memory"):
                self.market_memory = []

            self.market_memory.append({
                "trend": trend,
                "zone": zone,
                "flow": flow,
                "mode": market_mode,
                "close": close
            })

            self.market_memory = self.market_memory[-20:]

            # -------------------------
            # TREND FATIGUE
            # -------------------------
            trend_count = 0

            for m in reversed(self.market_memory):

                if trend == "UP" and m["trend"] == "UP":
                    trend_count += 1

                elif trend == "DOWN" and m["trend"] == "DOWN":
                    trend_count += 1

                else:
                    break

            if trend_count >= 8:
                story_flags.append("TREND_FATIGUE")

            # -------------------------
            # LATE TREND CHASE
            # -------------------------
            if (
                trend_count >= 7
                and zone == "HIGH"
                and signal == "CE"
                and flow > 5
            ):
                story_flags.append("LATE_CE_CHASE")

            if (
                trend_count >= 7
                and zone == "LOW"
                and signal == "PE"
                and flow < -5
            ):
                story_flags.append("LATE_PE_CHASE")

            # -------------------------
            # REGIME CHANGE
            # -------------------------
            recent_modes = []

            for m in self.market_memory[-5:]:
                recent_modes.append(m["mode"])

            if len(set(recent_modes)) >= 3:
                story_flags.append("REGIME_SHIFT")

            if story_flags:
                self.log(
                    "STORY",
                    f"🧠 STORY WARNING | "
                    f"{signal} | "
                    f"{' | '.join(story_flags)} | "
                    f"trend_count={trend_count}"
                )

            # HIGH CONFIDENCE DANGEROUS BLOCK
            if (
                (
                    "LATE_CE_CHASE" in story_flags
                )
                and final_confidence <= 70
                and not early_entry_qualified
            ):
                self.log(
                    "FILTER",
                    f"🚫 BLOCK STORY TRADE | "
                    f"{signal} | "
                    f"flags={','.join(story_flags)}"
                )
                self.log("DOCTOR","BLOCKED: STORY_OR_DNA")
                self.log("GATE_TRACE","GATE=STORY_OR_DNA")
                return None

            # =====================================
            # 🧬 SURVIVAL INTELLIGENCE (LOG ONLY)
            # =====================================

            survival_flags = []

            if market_mode == "TRAP_HEAVY":
                survival_flags.append("TRAP_HEAVY")

            if len(self.flow_history) >= 4:
                recent_flow = self.flow_history[-5:]
                flips = 0

                for i in range(1, len(recent_flow)):
                    prev = recent_flow[i - 1]
                    curr = recent_flow[i]

                    if (prev > 0 and curr < 0) or (prev < 0 and curr > 0):
                        flips += 1

                if flips >= 3:
                    survival_flags.append("FLOW_FLIP")

            if trend == "RANGE" and volatility == "HIGH":
                survival_flags.append("ROTATIONAL")

            if final_confidence <= 50:
                survival_flags.append("LOW_CONF")

            if survival_flags:
                self.log(
                    "SURVIVAL",
                    f"⚠️ DNA WARNING | "
                    f"{signal} | "
                    f"{' | '.join(survival_flags)} | "
                    f"mode={market_mode} "
                    f"conf={confidence}% "
                    f"flow={flow:.2f}"
                )

            # =====================================
            # AI ENTRY SAFETY FILTER
            # =====================================
            strong_trend = (
                (
                    final_confidence >= 90
                    and market_mode in ("TRENDING", "EXPLOSIVE")
                    and abs(flow) >= 15
                )
                or (
                    early_entry_qualified
                    and market_mode in ("TRENDING", "EXPLOSIVE")
                    and abs(flow) >= 12
                    and oc_score > 0
                )
            )

            flow_flip_risk = "FLOW_FLIP" in survival_flags

            doctor_weak = final_confidence < 60
            option_weak = oc_score <= 0

            if flow_flip_risk:
                self.log(
                    "SURVIVAL",
                    f"🧬 FLOW_FLIP ADVISOR | doctor_weak={doctor_weak} | option_weak={option_weak} | OC={oc_score} | CONF={final_confidence}"
                )

                if (
                    doctor_weak
                    and option_weak
                    and not strong_trend
                    and not early_entry_qualified
                ):
                    self.log(
                        "FILTER",
                        "🚫 FLOW_FLIP CONSENSUS -> NO TRADE"
                    )
                    self.log("DOCTOR","BLOCKED: FLOW_FLIP_CONSENSUS")
                    self.log("GATE_TRACE","GATE=FLOW_FLIP")
                    return None

            # =====================================
            # 🔬 TOP CHASE FORENSICS (LOG ONLY)
            # =====================================

            top_chase_flags = []

            if (
                signal == "CE"
                and market_mode == "EXPLOSIVE"
                and zone == "HIGH"
            ):

                if avg_flow < 8:
                    top_chase_flags.append("WEAK_AVG")

                if "FLOW_FLIP" in survival_flags:
                    top_chase_flags.append("FLOW_FLIP")

                if "REGIME_SHIFT" in story_flags:
                    top_chase_flags.append("REGIME_SHIFT")

                if top_chase_flags:
                    self.log(
                        "FORENSICS",
                        f"🧪 TOP_CHASE_RISK | "
                        f"{signal} | "
                        f"flags={','.join(top_chase_flags)} | "
                        f"flow={flow:.2f} "
                        f"avg={avg_flow:.2f}"
                    )

            # =====================================
            # 🛡 SAFE DNA BLOCK (PROVEN CASE ONLY)
            # =====================================
            if (
                "FLOW_FLIP" in survival_flags
                and "LOW_CONF" in survival_flags
                and not early_entry_qualified
            ):
                self.log(
                    "FILTER",
                    "🚫 BLOCK DNA TRADE | "
                    f"{signal} | "
                    f"flags={','.join(survival_flags)}"
                )
                self.log("DOCTOR","BLOCKED: STORY_OR_DNA")
                return None

            self.log(
                "FORENSIC",
                f"GATE_CHECK mode={market_mode} conf={final_confidence} signal={signal} vol={volatility}"
            )

            # =====================================
            # AI QUALITY GATE
            # =====================================
            # BALANCED mode normally requires final confidence >= 70.
            # Controlled exception: allow a strong structure-confirmed setup
            # only when BOS direction, flow and OC V4 all agree with the signal.
            balanced_strong_exception = False

            if (
                market_mode in ("BALANCED", "ROTATIONAL")
                and final_confidence < 70
                and not early_entry_qualified
            ):
                bos_matches = (
                    latest_bos
                    and (
                        (signal == "CE" and latest_bos_direction in ("UP", "BULLISH"))
                        or
                        (signal == "PE" and latest_bos_direction in ("DOWN", "BEARISH"))
                    )
                )

                flow_matches = (
                    (signal == "CE" and flow >= 6)
                    or
                    (signal == "PE" and flow <= -6)
                )

                oc_strong_allow = (
                    analysis
                    and confirmation.get("score", 0) >= 70
                    and confirmation["trade_permission"].get(signal, "ALLOW") == "ALLOW"
                )

                balanced_strong_exception = (
                    bos_matches
                    and flow_matches
                    and (
                        oc_strong_allow
                        or abs(oc_score) >= 30
                    )
                )

                if balanced_strong_exception:
                    self.log(
                        "FILTER",
                        f"✅ BALANCED STRONG EXCEPTION | {signal} | "
                        f"BOS={latest_bos_direction} | FLOW={flow:.2f} | "
                        f"OC_SCORE={confirmation['score']} | FINAL={final_confidence}%"
                    )
                else:
                    self.log(
                        "FILTER",
                        f"🚫 AI QUALITY GATE | BALANCED raw={confidence}% final={final_confidence}%"
                    )
                    self.log("DOCTOR","BLOCKED: LOW_QUALITY_BALANCED")
                    self.log("FORENSIC","BLOCKED_BY_AI_GATE")
                    self.log("GATE_TRACE","GATE=AI_QUALITY")
                    return None

            board = shared_state.get_market_intelligence()

            reasons = []

            if board.get("trend") == "UP":
                reasons.append("TREND_UP")
            elif board.get("trend") == "DOWN":
                reasons.append("TREND_DOWN")

            if board.get("flow", 0) > 0:
                reasons.append("FLOW_POSITIVE")
            elif board.get("flow", 0) < 0:
                reasons.append("FLOW_NEGATIVE")

            pcr = board.get("pcr")
            if pcr is not None:
                if pcr > 1:
                    reasons.append("PCR_BULLISH")
                elif pcr < 1:
                    reasons.append("PCR_BEARISH")


            entry_bias = "NEUTRAL"

            if signal == "CE":
                entry_bias = "BULLISH"
            elif signal == "PE":
                entry_bias = "BEARISH"

            shared_state.update_market_intelligence(
                entry_bias=entry_bias,
                reason=story_flags + survival_flags
            )

            self.log(
                "MARKET_CONTEXT",
                f"DIR={signal} | "
                f"MODE={board.get('market_mode')} | "
                f"CONF={board.get('confidence')} | "
                f"PCR={board.get('pcr')} | "
                f"BIAS={board.get('market_bias')} | "
                f"BIAS_SCORE={board.get('market_bias_score')} | "
                f"DOM={board.get('dominant_side')} | "
                f"OC={board.get('oc_score')} | "
                f"REASONS={','.join(reasons)}"
            )

            self.log(
                "FORENSIC_ENTRY",
                f"DIR={signal} | "
                f"CONF={final_confidence} | "
                f"FLOW={flow:.2f} | "
                f"AVG={avg_flow:.2f} | "
                f"MODE={market_mode} | "
                f"TREND={trend} | "
                f"ZONE={zone} | "
                f"OC={oc_score}"
            )

            self.last_signal = signal
            self.cooldown = 2

            self.log(
                "BRAIN",
                f"🎯 SIGNAL {signal} | "
                f"mode={market_mode} | "
                f"{zone} {trend} | "
                f"conf={final_confidence}% | "
                f"flow={flow:.2f} avg={avg_flow:.2f}"
            )

            return {
                "direction": signal,
                "price": close,
                "market_mode": market_mode,
                "confidence": final_confidence,
                "flow": flow,
                "avg_flow": avg_flow,

                # EARLY ENTRY FOOTPRINT
                "early_entry": bool(early_entry_qualified),
                "entry_origin": (
                    "EARLY"
                    if early_entry_qualified
                    else "NORMAL"
                )
            }

        self.log(
            "DOCTOR",
            f"NO_SIGNAL trend={trend} zone={zone} flow={flow:.2f} avg={avg_flow:.2f} mode={market_mode} vol={volatility} conf={confidence}"
        )
        return None
