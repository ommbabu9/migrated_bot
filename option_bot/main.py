import time
import re
from datetime import datetime
from datetime import time as dt_time

try:
    import pandas as pd
except Exception:
    pd = None

from option_bot.brain.brain_controller import BrainController
from option_bot.structure.structure_engine import StructureEngine
from option_bot.engine.labour_engine import LabourEngine
from option_bot.risk.global_position_manager import GlobalPositionManager
from option_bot.engine.exit_logic import ExitLogic
from option_bot.risk.pro_risk_manager import ProRiskManager
from option_bot.logs.trade_logger import log_trade
from option_bot.ai_ml.option_chain_observer import OptionChainObserver
from option_bot.selection.option_selector import select_option
# Patch 1: Position Sync Import Added
from option_bot.execution.position_sync import sync_position_from_broker
from option_bot.risk_lab.position_state import clear_runtime_position


# ==========================
# MARKET TIME CHECK
# ==========================
def is_market_open():
    now = datetime.now().time()

    market_start = dt_time(9, 15)
    market_end = dt_time(15, 30)

    return market_start <= now <= market_end



# ==========================
# 📈 RSI FORENSIC OBSERVER
# ==========================
price_memory = []

def forensic_rsi(price, period=14):
    try:
        global price_memory

        price_memory.append(float(price))

        if len(price_memory) > 100:
            price_memory = price_memory[-100:]

        if len(price_memory) < period + 1:
            return None

        gains = []
        losses = []

        recent = price_memory[-(period+1):]

        for i in range(1, len(recent)):
            diff = recent[i] - recent[i-1]

            if diff > 0:
                gains.append(diff)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(diff))

        avg_gain = sum(gains) / period
        avg_loss = sum(losses) / period

        if avg_loss == 0:
            rsi = 100
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))

        slope = 0
        if len(recent) >= 3:
            slope = recent[-1] - recent[-3]

        zone = "MID"

        if rsi >= 70:
            zone = "OVERBOUGHT"
        elif rsi <= 30:
            zone = "OVERSOLD"
        elif 45 <= rsi <= 55:
            zone = "HIGHWAY"

        return {
            "rsi": round(rsi, 2),
            "slope": round(slope, 2),
            "zone": zone
        }

    except Exception:
        return None


# ==========================
# LOGGER
# ==========================
def log(tag, msg):
    now = datetime.now()
    print(
        f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] "
        f"[{tag}] {msg}",
        flush=True
    )


# ==========================
# INIT
# ==========================
brain = BrainController(log)
structure_engine = StructureEngine(log)
observer = OptionChainObserver()

import threading
import option_bot.runtime.shared_state as shared_state
threading.Thread(
    target=observer.observe_market,
    daemon=True,
    name="OptionChainMarketObserver"
).start()

log("OPTION_CHAIN", "✅ MARKET OBSERVER THREAD STARTED")

risk_manager = ProRiskManager(log)

engine = LabourEngine(log, risk_manager)
risk = GlobalPositionManager(log)
exit_logic = ExitLogic(log)

engine.global_pm = risk

# Patch 2: Restore broker position after restart
synced_position = sync_position_from_broker()

if synced_position:
    restored_position = {
        "direction": (
            "CE"
            if synced_position["symbol"].endswith("CE")
            else "PE"
        ),
        "price": synced_position["avg_price"],
        "entry_price": synced_position["avg_price"],
        "symbol": synced_position["symbol"],
        "trade_id": "BROKER_SYNC",
        "side": synced_position["side"],
        "qty": synced_position["qty"],
    }

    if risk.register(restored_position):
        log(
            "PM",
            f"🔄 BROKER POSITION RESTORED INTO GLOBAL PM | "
            f"{restored_position['symbol']} @ "
            f"{restored_position['entry_price']}"
        )

        # Restore executor memory for broker-synced position
        try:
            from option_bot.execution.executor_factory import get_executor

            synced_executor = get_executor()

            if hasattr(synced_executor, "_entry_data"):
                synced_executor._entry_data["BROKER_SYNC"] = {
                    "price": restored_position["entry_price"],
                    "side": restored_position["side"],
                    "type": restored_position["direction"],
                }

                log(
                    "PM",
                    "✅ BROKER_SYNC EXECUTOR MEMORY RESTORED"
                )

        except Exception as ex:
            log(
                "PM",
                f"🚨 BROKER_SYNC EXECUTOR MEMORY RESTORE ERROR {ex}"
            )
    else:
        log(
            "PM",
            "🚨 BROKER POSITION FOUND BUT GLOBAL PM RESTORE FAILED"
        )


# ==========================
# PATTERN
# ==========================
pattern = re.compile(
    r"\[(\d{2}:\d{2})\]\s+\[CANDLE\]\s+"
    r"O:(-?\d+\.?\d*)\s+"
    r"H:(-?\d+\.?\d*)\s+"
    r"L:(-?\d+\.?\d*)\s+"
    r"C:(-?\d+\.?\d*).*"
    r"\[FLOW\]\s+(-?\d+\.?\d*)"
)


# ==========================
# LIVE FILE READER
# ==========================
def read_live_data(file_path):

    with open(file_path, "r") as f:

        # LIVE MODE
        f.seek(0, 2)

        while True:

            line = f.readline()

            if not line:
                time.sleep(0.5)
                continue

            match = pattern.search(line)

            if not match:
                continue

            try:
                t, o, h, l, c, flow = match.groups()

                yield {
                    "time": t,
                    "open": float(o),
                    "high": float(h),
                    "low": float(l),
                    "close": float(c),
                    "flow": float(flow)
                }

            except Exception as e:
                log("PARSE", f"❌ PARSE ERROR {e}")
                continue


print("\n" + "=" * 80)
print(f"🚀 SESSION START | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 80)
print("🚀 LIVE BOT STARTED")

startup_time = time.time()

# ==========================
# OPTION CHAIN MINUTE CLOCK
# ==========================
last_oc_minute = None


# duplicate candle guard
last_processed_candle = None


# ==========================
# MAIN LOOP
# ==========================
for row in read_live_data("merged.txt"):

    # -------------------------
    # MARKET CLOSED SAFETY
    # -------------------------
    if not is_market_open():
        log("SYSTEM", "⏸ MARKET CLOSED")
        time.sleep(1)
        continue

    # ==========================
    # 🕒 MARKET_CLOSE_GUARD_V2
    # ==========================
    now = datetime.now()

    # 3:10 PM → verified force exit
    if (
        now.hour == 15
        and now.minute >= 10
    ):

        if risk.has_position():

            log(
                "TIME",
                "🔒 3:10 PM FORCE EXIT"
            )

            position = risk.get_position()

            if position:
                try:
                    from option_bot.execution.executor_factory import get_executor

                    executor = get_executor()

                    exit_price = executor.ltp(
                        position["symbol"]
                    )

                    if exit_price is None:
                        log(
                            "TIME",
                            "🚨 3:10 EXIT LTP FAILED — POSITION KEPT ACTIVE"
                        )
                    else:
                        exit_result = executor.exit(
                            trade_id=position["trade_id"],
                            symbol=position["symbol"],
                            side=position.get("side", "BUY"),
                            qty=position.get("qty", 65),
                            exit_price=exit_price,
                            reason="MARKET_CLOSE_310"
                        )

                        if exit_result:
                            risk.close_position()
                            clear_runtime_position()
                            exit_logic.active_trade = None
                            brain.last_signal = None

                            log(
                                "TIME",
                                "✅ 3:10 FORCE EXIT VERIFIED — POSITION CLOSED"
                            )
                            log(
                                "DOCTOR",
                                "LAST_SIGNAL RESET"
                            )
                        else:
                            log(
                                "TIME",
                                "🚨 3:10 FORCE EXIT FAILED — POSITION KEPT ACTIVE"
                            )

                except Exception as ex:
                    log(
                        "TIME",
                        f"❌ 3:10 FORCE EXIT ERROR {ex}"
                    )
                    log(
                        "TIME",
                        "🚨 POSITION KEPT ACTIVE"
                    )

        time.sleep(1)
        continue

    # -------------------------
    # STARTUP WARMUP
    # -------------------------
    if time.time() - startup_time < 120:
        log("SYSTEM", "⏳ STARTUP WARMUP")
        continue

    candle = {
        "time": row["time"],
        "open": row["open"],
        "high": row["high"],
        "low": row["low"],
        "close": row["close"]
    }

    flow = row["flow"]
    price = row["close"]

    # -------------------------
    # DUPLICATE CANDLE FILTER
    # -------------------------
    candle_key = (
        candle["open"],
        candle["high"],
        candle["low"],
        candle["close"],
        flow
    )

    if candle_key == last_processed_candle:
        log("FILTER", "🔁 DUPLICATE CANDLE SKIPPED")
        continue

    last_processed_candle = candle_key

    # -------------------------
    # INVALID FLAT CANDLE FILTER
    # -------------------------
    if (
        candle["open"] ==
        candle["high"] ==
        candle["low"] ==
        candle["close"]
    ):
        log("FILTER", "❌ FLAT INVALID CANDLE")
        continue

    # -------------------------
    # INVALID PRICE FILTER
    # -------------------------
        # TEMP DISABLED: Spot price can be >10000
        # log("FILTER", f"❌ INVALID PRICE {price}")
        # continue

    # -------------------------
    # DATA LOG
    # -------------------------
    log(
        "DATA",
        f"O:{candle['open']} "
        f"H:{candle['high']} "
        f"L:{candle['low']} "
        f"C:{candle['close']} "
        f"FLOW:{flow}"
    )

    # -------------------------
    # BRAIN
    # -------------------------
    try:
        log("TRACE", "BEFORE on_candle")

        print(f"[MAIN_CANDLE] TIME={candle.get('time')} CLOSE={candle.get('close')}")
        structure = structure_engine.update(candle)

        # CURRENT NIFTY SPOT FOR STRUCTURE-AWARE EXIT
        shared_state.latest_nifty_spot = candle.get("close")
        shared_state.latest_nifty_time = candle.get("time")

        shared_state.latest_structure = structure["structure"]

        # Preserve raw Dow / StructureEngine trend separately.
        # Brain may later overwrite latest_trend with ACTIVE trend.
        shared_state.latest_structure_trend = structure["trend"]
        shared_state.latest_trend = structure["trend"]

        shared_state.latest_bos = structure["bos"]
        shared_state.latest_bos_direction = structure["bos_direction"]

        shared_state.latest_choch = structure["choch"]
        shared_state.latest_choch_direction = structure["choch_direction"]

        # EARLY HUNTER — LIQUIDITY OBSERVATION ONLY
        # No entry/exit behaviour change.
        shared_state.latest_liquidity = structure.get("liquidity", False)
        shared_state.latest_liquidity_side = structure.get("liquidity_side")
        shared_state.latest_liquidity_level = structure.get("liquidity_level")
        shared_state.latest_liquidity_direction = structure.get("liquidity_direction")
        shared_state.latest_liquidity_event = structure.get("latest_liquidity_event")
        shared_state.latest_order_block = structure.get("latest_order_block")

        shared_state.nearest_liquidity_above = structure.get("nearest_liquidity_above")
        shared_state.nearest_liquidity_below = structure.get("nearest_liquidity_below")

        # EARLY HUNTER — REMEMBER LAST CONFIRMED LIQUIDITY SWEEP
        # Observation/memory only. No trade behaviour change.
        if structure.get("liquidity"):
            shared_state.last_confirmed_liquidity_side = structure.get("liquidity_side")
            shared_state.last_confirmed_liquidity_direction = structure.get("liquidity_direction")
            shared_state.last_confirmed_liquidity_level = structure.get("liquidity_level")
            shared_state.last_confirmed_liquidity_time = candle.get("time")

        # STRUCTURE LEVELS FOR EXIT ENGINE
        shared_state.latest_structure_high = structure.get("last_high")
        shared_state.latest_structure_low = structure.get("last_low")

        # REMEMBER LAST CONFIRMED BOS / CHOCH
        if structure.get("bos") and structure.get("bos_direction"):
            shared_state.last_confirmed_bos_direction = structure["bos_direction"]
            shared_state.last_confirmed_bos_time = candle.get("time")

        if structure.get("choch") and structure.get("choch_direction"):
            shared_state.last_confirmed_choch_direction = structure["choch_direction"]
            shared_state.last_confirmed_choch_time = candle.get("time")

        shared_state.update_market_intelligence(
            structure=structure,
            trend=structure.get("trend"),
            market_intent=structure.get("market_intent", "NEUTRAL"),
            structure_strength=structure.get("strength", 0),
            bos=structure.get("bos"),
            bos_direction=structure.get("bos_direction"),
            choch=structure.get("choch"),
            choch_direction=structure.get("choch_direction"),
            latest_liquidity_event=structure.get("latest_liquidity_event"),
            latest_order_block=structure.get("latest_order_block"),
            intent_reason=structure.get("intent_reason", []),
        )

        log("STRUCTURE", f"{structure}")

        decision = brain.on_candle(candle, flow)
        log("TRACE", f"AFTER on_candle decision={decision}")

        if decision:
            log(
                "DOCTOR",
                f"DECISION={decision['direction']} "
                f"CONF={decision['confidence']} "
                f"MODE={decision['market_mode']}"
            )

    except Exception as e:
        import traceback
        traceback.print_exc()
        log("BRAIN", f"❌ ERROR {e}")
        continue

    # -------------------------
    # ENTRY
    # -------------------------
    try:
        if decision and risk_manager.can_trade():

            # ==========================
            # PRESELECT OPTION FOR OPTION CHAIN
            # ==========================
            try:
                selected = select_option(decision["direction"])
                decision["selected_option"] = selected
                decision["spot"] = selected["spot"]
                decision["expiry"] = selected["expiry"]

                if (
                    decision["spot"] != selected["spot"]
                    or decision["expiry"] != selected["expiry"]
                ):
                    log("OPTION_CHAIN", "❌ SPOT/EXPIRY MISMATCH")
                    continue

            except Exception as ex:
                log("OPTION_CHAIN", f"PRESELECT ERROR {ex}")
                continue


            now = datetime.now()

            # ==========================
            # OPTION CHAIN CONFIRMATION
            # ==========================
            try:
                if decision is None:
                    oc = None
                    log("OPTION_CHAIN", "SKIP: decision=None")

                elif "spot" not in decision or "expiry" not in decision:
                    log("OPTION_CHAIN", "SKIP: spot/expiry not ready")
                    oc = None
                else:
                    log("OPTION_CHAIN","ENTER fetch_chain")

                    oc = shared_state.last_option_chain_analysis
                    if oc is None:
                        oc = observer.fetch_chain(
                            spot=decision["spot"],
                            expiry=decision["expiry"]
                        )

                    log("OPTION_CHAIN",f"EXIT fetch_chain oc={oc is not None}")

                if oc:
                    from option_bot.ai_ml.option_chain_confirmation import OptionChainConfirmation

                    oc_result = OptionChainConfirmation().confirm(
                        oc["analysis"]
                    )

                    log(
                        "OPTION_CHAIN",
                        f"BIAS={oc_result['direction']} "
                        f"PCR={oc['analysis']['pcr']} "
                        f"S={oc_result['levels']['primary_support']} "
                        f"R={oc_result['levels']['primary_resistance']}"
                    )

                    # V4 trade_permission is the single authority for
                    # Option Chain hard blocking. Direction labels alone
                    # (BULLISH/BEARISH) must not create an unconditional veto.
                    oc_trade_state = oc_result["trade_permission"].get(
                        decision["direction"],
                        "ALLOW"
                    )

                    log(
                        "OPTION_CHAIN",
                        f"V4_PERMISSION DIR={decision['direction']} "
                        f"SCORE={oc_result['score']} "
                        f"BIAS={oc_result['bias']} "
                        f"STATE={oc_trade_state}"
                    )

                    if oc_trade_state == "BLOCK":

                        # EARLY ENTRY FOOTPRINT:
                        # Early-qualified trade has already passed the
                        # Brain's structure/flow/BOS qualification.
                        # Keep the normal OC hard block unchanged for
                        # every NORMAL trade.
                        if decision.get("early_entry", False):
                            log(
                                "EARLY_ENTRY",
                                f"⚡ MAIN OC GATE OPEN | "
                                f"DIR={decision['direction']} | "
                                f"ORIGIN={decision.get('entry_origin', 'EARLY')} | "
                                f"OC_SCORE={oc_result['score']} | "
                                f"STATE={oc_trade_state}"
                            )
                        else:
                            log(
                                "OPTION_CHAIN",
                                f"BLOCK {decision['direction']} : V4 STRONG CONTRADICTION "
                                f"SCORE={oc_result['score']}"
                            )
                            continue

            except Exception as ex:
                log(
                    "OPTION_CHAIN",
                    f"ERROR {ex}"
                )

            # REAL EXPIRY DATE DETECTION
            is_expiry_day = False

            try:
                expiry = decision.get("expiry")

                if expiry:
                    is_expiry_day = (
                        expiry == now.date()
                    )
            except Exception:
                pass

            # Real expiry day → no new entry after 11 AM
            if is_expiry_day and now.hour >= 11:

                log(
                    "FILTER",
                    "🚫 EXPIRY MODE BLOCK | AFTER 11AM"
                )

                continue

            # ==========================
            # 🚫 NO NEW ENTRY AFTER 3:10 PM
            # ==========================
            if (
                now.hour == 15
                and now.minute >= 10
                and not risk.has_position()
            ):

                log(
                    "TIME",
                    "🚫 NO NEW ENTRY AFTER 3:10 PM"
                )

                continue

            before = risk.has_position()

            # ==========================
            # 🧠 SMART THESIS REVERSAL
            # ==========================
            try:

                active_trade = (
                    exit_logic.active_trade
                )

                if (
                    active_trade
                    and decision
                ):

                    current_dir = (
                        active_trade.get(
                            "direction"
                        )
                    )

                    current_conf = (
                        active_trade.get(
                            "confidence",
                            0
                        )
                    )

                    new_dir = (
                        decision.get(
                            "direction"
                        )
                    )

                    new_conf = (
                        decision.get(
                            "confidence",
                            0
                        )
                    )

                    new_mode = (
                        decision.get(
                            "market_mode",
                            ""
                        )
                    )

                    # ==========================
                    # 📈 RSI_CONFIDENCE_ASSIST_V1
                    # ==========================
                    try:

                        rsi_data = forensic_rsi(
                            candle["close"]
                        )

                        if (
                            rsi_data
                            and 75 <= new_conf < 90
                        ):

                            old_conf = new_conf
                            rsi = rsi_data["rsi"]

                            boost = 0
                            reason = "NEUTRAL"

                            # CE SUPPORT
                            if new_dir == "CE":

                                if rsi > 58:
                                    boost = 5
                                    reason = "BULLISH_SUPPORT"

                                elif rsi < 42:
                                    boost = -8
                                    reason = "BEARISH_OPPOSE"

                            # PE SUPPORT
                            elif new_dir == "PE":

                                if rsi < 42:
                                    boost = 5
                                    reason = "BEARISH_SUPPORT"

                                elif rsi > 58:
                                    boost = -8
                                    reason = "BULLISH_OPPOSE"

                            new_conf += boost

                            if new_conf > 100:
                                new_conf = 100

                            log(
                                "RSI",
                                f"[RSI_ASSIST] "
                                f"OLD_CONF={old_conf} | "
                                f"RSI={rsi} | "
                                f"BOOST={boost} | "
                                f"NEW_CONF={new_conf} | "
                                f"REASON={reason}"
                            )

                    except Exception as ex:
                        log(
                            "RSI",
                            f"❌ RSI ASSIST FAIL {ex}"
                        )

                    # ==========================
                    # 🩺 DOCTOR STAMP FORENSIC
                    # ==========================
                    try:
                        stamp = (
                            f"[DOCTOR_STAMP] "
                            f"DATE={datetime.now().strftime('%Y-%m-%d')} | "
                            f"TIME={datetime.now().strftime('%H:%M:%S')} | "
                            f"MODE={new_mode} | "
                            f"DIR={new_dir} | "
                            f"CONF={new_conf}% | "
                            f"ACTIVE={current_dir}"
                        )

                        log(
                            "DOCTOR",
                            stamp
                        )

                        # ==========================
                        # 📈 RSI FORENSIC OBSERVER
                        # ==========================
                        try:

                            if rsi_data:
                                log(
                                    "RSI",
                                    f"[RSI_FORENSIC] "
                                    f"RSI={rsi_data['rsi']} | "
                                    f"SLOPE={rsi_data['slope']} | "
                                    f"ZONE={rsi_data['zone']} | "
                                    f"MODE={new_mode} | "
                                    f"DIR={new_dir} | "
                                    f"CONF={new_conf}"
                                )

                        except Exception as ex:
                            log(
                                "RSI",
                                f"❌ RSI FAIL {ex}"
                            )

                    except Exception as ex:
                        log(
                            "DOCTOR",
                            f"❌ DOCTOR STAMP FAIL {ex}"
                        )

                    opposite_signal = (
                        (
                            current_dir == "CE"
                            and new_dir == "PE"
                        )
                        or
                        (
                            current_dir == "PE"
                            and new_dir == "CE"
                        )
                    )

                    if (
                        opposite_signal
                        and current_conf <= 70
                        and new_conf >= 90
                        and new_mode in (
                            "TRENDING",
                            "EXPLOSIVE"
                        )
                    ):

                        log(
                            "REVERSAL",
                            f"🚨 THESIS REVERSAL EXIT | "
                            f"{current_dir} -> {new_dir} | "
                            f"OLD={current_conf}% "
                            f"NEW={new_conf}% "
                            f"MODE={new_mode}"
                        )

                        if (
                            exit_logic.active_trade
                        ):
                            exit_logic.active_trade[
                                "sl_hits"
                            ] = 2

            except Exception as e:
                log(
                    "REVERSAL",
                    f"❌ ERROR {e}"
                )

            try:
                decision["confidence"] = new_conf
            except Exception:
                pass

            # ==========================================
            # EARLY HUNTER — OPPOSITE SIGNAL
            # OLD THESIS EXIT ONLY
            # NEW OPPOSITE ENTRY MUST WAIT FOR NEXT CYCLE
            # ==========================================
            try:
                eh_active = exit_logic.active_trade

                eh_opposite = (
                    eh_active
                    and decision.get("early_entry", False)
                    and (
                        (
                            eh_active.get("direction") == "CE"
                            and decision.get("direction") == "PE"
                        )
                        or
                        (
                            eh_active.get("direction") == "PE"
                            and decision.get("direction") == "CE"
                        )
                    )
                )

                if eh_opposite:
                    log(
                        "EARLY_HUNTER",
                        f"🎯 OPPOSITE RE-PROBE | "
                        f"{eh_active.get('direction')} -> "
                        f"{decision.get('direction')} | FORCE OLD THESIS EXIT"
                    )

                    eh_active["sl_hits"] = 2
                    eh_exit = exit_logic.on_price(price)

                    if eh_exit:
                        # ExitLogic already executed the old-position exit.
                        # Main synchronizes GlobalPositionManager + persisted state.
                        risk.close_position()
                        clear_runtime_position()

                        log(
                            "EARLY_HUNTER",
                            "✅ OLD POSITION CLOSED — OPPOSITE ENTRY DEFERRED"
                        )

                    # CRITICAL:
                    # Opposite signal is NOT allowed to open a new position
                    # in the same cycle. Require a fresh candle/cycle.
                    log(
                        "EARLY_HUNTER",
                        "🚫 SAME-CYCLE OPPOSITE ENTRY BLOCKED"
                    )
                    continue

            except Exception as ex:
                log(
                    "EARLY_HUNTER",
                    f"❌ SAME CYCLE RE-PROBE ERROR {ex}"
                )
            # Re-check position immediately before entry.
            # Required for EARLY HUNTER same-cycle reversal:
            # old position may have been closed just above.
            before_entry = risk.has_position()

            engine.on_signal(decision)

            if not before_entry and risk.has_position():

                exit_logic.on_entry(decision)

                #risk_manager.on_new_trade()

                continue

    except Exception as e:
        log("ENTRY", f"❌ ERROR {e}")

    # -------------------------
    # EXIT
    # -------------------------
    try:
        if risk.has_position():

            # ==========================================================
            # 🔥 FIX: EXIT MUST USE ACTIVE OPTION PREMIUM
            # NOT NIFTY SPOT / LOGGER PRICE
            # ==========================================================
            exit_price = price

            try:
                active_trade = exit_logic.active_trade

                if active_trade:
                    active_symbol = active_trade.get("symbol")

                    cache = getattr(
                        shared_state,
                        "live_option_cache",
                        {}
                    )

                    if active_symbol and isinstance(cache, dict):
                        cache_key = (
                            active_symbol
                            if active_symbol.startswith("NFO:")
                            else f"NFO:{active_symbol}"
                        )

                        option_data = cache.get(cache_key)

                        if isinstance(option_data, dict):
                            cached_ltp = option_data.get("last_price")

                            if cached_ltp is not None:
                                cached_ltp = float(cached_ltp)

                                if cached_ltp > 0:
                                    exit_price = cached_ltp

                                    print(
                                        f"[EXIT_PRICE_SOURCE] "
                                        f"OPTION_CACHE | "
                                        f"SYMBOL={active_symbol} | "
                                        f"LTP={exit_price}"
                                    )
                                else:
                                    print(
                                        f"[EXIT_PRICE_SOURCE] "
                                        f"CACHE_LTP_INVALID | "
                                        f"SYMBOL={active_symbol} | "
                                        f"USING_PREVIOUS_PRICE={price}"
                                    )
                        else:
                            print(
                                f"[EXIT_PRICE_SOURCE] "
                                f"CACHE_MISS | "
                                f"SYMBOL={active_symbol} | "
                                f"USING_PREVIOUS_PRICE={price}"
                            )

            except Exception as ex:
                print(
                    f"[EXIT_PRICE_SOURCE] "
                    f"ERROR={ex} | USING_PREVIOUS_PRICE={price}"
                )

            exit_signal = exit_logic.on_price(exit_price)

            if exit_signal:

                # ExitLogic is the sole owner of normal exit execution.
                # A returned exit_signal means ExitLogic already executed
                # the exit and cleared its active_trade state.
                log(
                    "ENGINE",
                    "➡️ EXIT CONFIRMED BY EXIT_LOGIC — SYNC GLOBAL PM"
                )

                # Account verified ExitLogic PnL exactly once
                exit_pnl = exit_signal.get("pnl")
                if exit_pnl is not None:
                    risk_manager.update_pnl(float(exit_pnl))
                    log(
                        "RISK",
                        f"✅ EXIT PNL ACCOUNTED | PNL={float(exit_pnl):.2f}"
                    )
                else:
                    log("RISK", "⚠️ EXIT CONFIRMED WITHOUT PNL")

                risk.close_position()
                clear_runtime_position()

                log(
                    "PM",
                    "✅ EXIT_LOGIC EXIT — GLOBAL POSITION CLEARED"
                )
            brain.last_signal = None
            log("DOCTOR", "LAST_SIGNAL RESET")

    except Exception as e:
        log("EXIT", f"❌ ERROR {e}")

    # -------------------------
    # TRACK POSITION
    # -------------------------
    try:
        if risk.has_position():
            risk.on_price(price)

    except Exception as e:
        log("TRACK", f"❌ ERROR {e}")
