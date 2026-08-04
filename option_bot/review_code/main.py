import time
import re
from datetime import datetime
from datetime import time as dt_time

try:
    import pandas as pd
except Exception:
    pd = None

from option_bot.brain.brain_controller import BrainController
from option_bot.engine.labour_engine import LabourEngine
from option_bot.risk.global_position_manager import GlobalPositionManager
from option_bot.engine.exit_logic import ExitLogic
from option_bot.risk.pro_risk_manager import ProRiskManager
from option_bot.logs.trade_logger import log_trade
from option_bot.ai_ml.option_chain_observer import OptionChainObserver
from option_bot.selection.option_selector import select_option
# Patch 1: Position Sync Import Added
from option_bot.execution.position_sync import sync_position_from_broker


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
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{tag}] {msg}")


# ==========================
# INIT
# ==========================
brain = BrainController(log)
observer = OptionChainObserver()

import threading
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
sync_position_from_broker()


# ==========================
# PATTERN
# ==========================
pattern = re.compile(
    r"CANDLE\] O:(-?\d+\.?\d*) H:(-?\d+\.?\d*) "
    r"L:(-?\d+\.?\d*) C:(-?\d+\.?\d*).*FLOW\] (-?\d+\.?\d*)"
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
                o, h, l, c, flow = match.groups()

                yield {
                    "open": float(o),
                    "high": float(h),
                    "low": float(l),
                    "close": float(c),
                    "flow": float(flow)
                }

            except Exception as e:
                log("PARSE", f"❌ PARSE ERROR {e}")
                continue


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
    # 🕒 MARKET_CLOSE_GUARD_V1
    # ==========================
    now = datetime.now()

    # 3:15 PM → force exit
    if (
        now.hour == 15
        and now.minute >= 15
    ):

        if risk.has_position():

            log(
                "TIME",
                "🔒 3:15 PM FORCE EXIT"
            )

            risk.close_position()
            brain.last_signal = None
            log("DOCTOR", "LAST_SIGNAL RESET")

        time.sleep(1)
        continue

    # -------------------------
    # STARTUP WARMUP
    # -------------------------
    if time.time() - startup_time < 120:
        log("SYSTEM", "⏳ STARTUP WARMUP")
        continue

    candle = {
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

                    if (
                        decision["direction"] == "CE"
                        and oc_result["bias"] == "BEARISH"
                    ):
                        log(
                            "OPTION_CHAIN",
                            "BLOCK CE : OPTION CHAIN BEARISH"
                        )
                        continue

                    if (
                        decision["direction"] == "PE"
                        and oc_result["bias"] == "BULLISH"
                    ):
                        log(
                            "OPTION_CHAIN",
                            "BLOCK PE : OPTION CHAIN BULLISH"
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

            engine.on_signal(decision)

            if not before and risk.has_position():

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

            exit_signal = exit_logic.on_price(price)

            if exit_signal:

                log("ENGINE", "➡️ EXIT TRADE")

                position = risk.get_position()

                if position:

                    try:
                        from option_bot.execution.executor_factory import get_executor

                        executor = get_executor()

                        executor.exit(
                            trade_id=position["trade_id"],
                            symbol=position["symbol"],
                            side="BUY",
                            qty=65,
                            exit_price=exit_signal["exit_price"],
                            reason="EXIT_LOGIC"
                        )

                    except Exception as ex:
                        log(
                            "EXECUTOR",
                            f"❌ EXECUTOR EXIT ERROR {ex}"
                        )

                risk.close_position()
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
