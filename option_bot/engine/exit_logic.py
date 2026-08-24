import traceback
# ================================
# 💰 EXIT LOGIC (REAL PREMIUM)
# ================================

from option_bot.ai_ml.sl_observer import (
    SLObserver
)

from option_bot.ai_ml.option_chain_observer import (
    OptionChainObserver
)

from option_bot.execution.executor_factory import (
    get_executor
)

import threading
from option_bot.runtime import shared_state

from option_bot.engine.hybrid_exit_judge import HybridExitJudge
from option_bot.engine.chief_decision import ChiefDecision


class ExitLogic:

    def __init__(self, log):

        self.log = log

        self.active_trade = None

        self.executor = get_executor()

        # 👀 READ ONLY SL OBSERVER
        self.observer = SLObserver()

        # 🧠 OPTION CHAIN AI
        if shared_state.__dict__.get("REPLAY_MODE", False):
            self.chain_observer = None
        else:
            self.chain_observer = OptionChainObserver()

        # 🩺 Hybrid Exit Judge
        self.hybrid_judge = HybridExitJudge(self.log)
        self.chief = ChiefDecision(self.log)

    # ==========================
    # ENTRY
    # ==========================

    def on_entry(self, trade):

        premium = trade["premium"]

        self.active_trade = {

            "direction":
            trade["direction"],

            "symbol":
            trade["symbol"],

            "trade_id":
            trade["trade_id"],

            "entry_price":
            premium,

            "confidence":
            trade.get(
                "confidence",
                0
            ),

            "market_mode":
            trade.get(
                "market_mode",
                "UNKNOWN"
            ),

            # EARLY ENTRY FOOTPRINT — metadata only
            "early_entry": bool(
                trade.get("early_entry", False)
            ),

            "entry_origin": trade.get(
                "entry_origin",
                "NORMAL"
            ),

            # ==========================
            # MODE BASED SL / TARGET
            # ==========================

            "mode":
            trade.get(
                "market_mode",
                "BALANCED"
            ),

            "sl":
            premium - (
                9 if trade.get("market_mode") == "TRENDING"
                else 10 if trade.get("market_mode") == "EXPLOSIVE"
                else 5 if trade.get("market_mode") == "BALANCED"
                else 4 if trade.get("market_mode") in ["SIDEWAYS","CHOP"]
                else 6
            ),

            "target":
            premium + (
                18 if trade.get("market_mode") == "TRENDING"
                else 22 if trade.get("market_mode") == "EXPLOSIVE"
                else 10 if trade.get("market_mode") == "BALANCED"
                else 8 if trade.get("market_mode") in ["SIDEWAYS","CHOP"]
                else 12
            ),

            "trail_started":
            False,

            # VERIFIED PROFIT LOCK:
            # arm at +6 premium points, hard-lock +5
            "profit_lock_armed":
            False,

            # EARLY HUNTER PAYOFF STATE
            # False probes may die small; accepted reversals earn room.
            "early_peak_profit":
            0.0,

            # NORMAL TRADE MFE — persistent maximum favorable profit
            "normal_peak_profit":
            0.0,

            "early_expansion_armed":
            False,

            "sl_hits":
            0,

            "entry_thesis": {
                "flow": trade.get("flow"),
                "trend": trade.get("trend"),
                "zone": trade.get("zone"),
                "confidence": trade.get("confidence", 0),
                "market_mode": trade.get("market_mode"),
                "oc_score": trade.get("oc_score"),
                "pcr": trade.get("pcr"),
                "writers": trade.get("writers"),
            },

            "thesis_score": None
        }

        shared_state.active_symbol = trade["symbol"]
        shared_state.active_direction = trade["direction"]

        self.log(
            "ENTRY",
            f"📌 ACTIVE {shared_state.active_direction} {shared_state.active_symbol}"
        )

        self.log(
            "EXIT",
            f"🟢 ENTRY SET | "
            f"ENTRY={premium} "
            f"SL={self.active_trade['sl']} "
            f"TARGET={self.active_trade['target']}"
        )

        # ==========================
        # 🧠 AI OPTION CHAIN
        # ==========================

        try:

            # Replay has no live OptionChainObserver thread.
            if self.chain_observer is None:
                self.log(
                    "AI",
                    "🎬 REPLAY | OPTION CHAIN OBSERVER SKIPPED"
                )
                return

            thread = threading.Thread(
                target=(
                    self.chain_observer
                    .observe_trade
                ),

                kwargs={

                    "trade_id":
                    trade["trade_id"],

                    "symbol":
                    trade["symbol"],

                    "brain_conf":
                    trade.get(
                        "confidence",
                        0
                    ),

                    "market_mode":
                    trade.get(
                        "market_mode",
                        "UNKNOWN"
                    ),


                      "spot":
                      trade.get("spot"),

                      "expiry":
                      trade.get("expiry"),

                    "minutes":
                    1
                },

                daemon=True
            )

            thread.start()

            self.log(
                "AI",
                "🧠 OPTION CHAIN "
                "OBSERVER STARTED"
            )

        except Exception as e:

            self.log(
                "AI",
                f"❌ CHAIN ERROR "
                f"{e}"
            )

    # ==========================
    # LIVE PRICE
    # ==========================

    def on_price(self, price):

        if not self.active_trade:
            return None

        trade = self.active_trade

        # SAFE DEFAULTS (avoid latest_* referenced before assignment)
        latest_flow = 0
        latest_trend = "RANGE"
        latest_structure_trend = "RANGE"
        latest_zone = "MID"
        latest_market_mode = "ROTATIONAL"
        latest_confidence = 0

        direction = (
            trade["direction"]
        )

        symbol = (
            trade["symbol"]
        )

        # ==========================
        # LIVE PREMIUM FETCH
        # ==========================

        try:

            replay_price = trade.get("replay_price")

            if replay_price is not None:

                live_premium = replay_price

                self.log(
                    "REPLAY",
                    f"🎬 REPLAY PREMIUM {symbol} = {live_premium}"
                )

            else:

                cache = getattr(shared_state, "live_option_cache", {})

                live_premium = None

                if cache:
                    live_premium = cache.get(f"NFO:{symbol}")

                if live_premium is None:
                    live_premium = (
                        self.executor
                        .ltp(symbol)
                    )

        except Exception as e:

            self.log(
                "EXIT",
                f"❌ PREMIUM "
                f"FETCH ERROR {e}"
            )

            return None

        self.log(
            "EXIT",
            f"📈 LIVE PREMIUM "
            f"{symbol} = "
            f"{live_premium}"
        )

        # ==========================
        # 👀 SL OBSERVER
        # ==========================

        self.observer.observe_candle(
            live_premium
        )

        # ==========================
        # PREMIUM HISTORY TRACKING
        # ==========================
        if "premium_history" not in trade:
            trade["premium_history"] = []

        trade["premium_history"].append(
            live_premium
        )

        # keep memory safe
        trade["premium_history"] = (
            trade["premium_history"][-10:]
        )

        # ==========================
        # 🧪 MOMENTUM HEALTH OBSERVER
        # ==========================
        try:

            ph = trade.get(
                "premium_history",
                []
            )

            score = 100

            # -------------------------
            # Premium PnL
            # -------------------------
            profit_now = live_premium - trade["entry_price"]

            # NORMAL TRADE MFE
            # Keep the highest favorable profit reached by normal trades.
            if not trade.get("early_entry", False):
                trade["normal_peak_profit"] = max(
                    trade.get("normal_peak_profit", 0.0),
                    profit_now
                )

            if profit_now <= -3:
                score -= 15
            if profit_now <= -6:
                score -= 15
            if profit_now <= -9:
                score -= 20
            elif profit_now >= 8:
                score += 5

            # -------------------------
            # Premium Speed
            # -------------------------
            recent_move = 0
            if len(ph) >= 3:
                recent_move = ph[-1] - ph[-3]

            if direction == "CE":
                if recent_move < -2:
                    score -= 15
                elif recent_move > 2:
                    score += 5
            else:
                if recent_move > 2:
                    score -= 15
                elif recent_move < -2:
                    score += 5

            # -------------------------
            # Confidence
            # -------------------------
            conf = trade.get("confidence", 50)

            if conf < 70:
                score -= 10
            if conf < 50:
                score -= 10

            # -------------------------
            # Flow Intelligence
            # -------------------------
            try:
                if direction == "CE":
                    if latest_flow < -5:
                        score -= 20
                    elif latest_flow > 5:
                        score += 10
                else:
                    if latest_flow > 5:
                        score -= 20
                    elif latest_flow < -5:
                        score += 10
            except Exception:
                pass

            # -------------------------
            # Structure Intelligence
            # -------------------------
            try:
                if direction == "CE":
                    if latest_structure_trend == "DOWN":
                        score -= 20
                    elif latest_structure_trend == "UP":
                        score += 10
                else:
                    if latest_structure_trend == "UP":
                        score -= 20
                    elif latest_structure_trend == "DOWN":
                        score += 10
            except Exception:
                pass

            score = max(0, min(100, score))

            status = (
                "MONSTER_ALIVE"
                if score >= 80
                else "HEALTHY"
                if score >= 60
                else "WEAK"
            )

            shared_state.update_market_intelligence(
                momentum_health=score
            )

            self.log(
                "MOMENTUM",
                f"[MOMENTUM] "
                f"HEALTH={score} | "
                f"STATUS={status}"
            )

        except Exception as ex:
            self.log(
                "MOMENTUM",
                f"❌ MOMENTUM FAIL {ex}"
            )

        # ==========================

        # ==========================================================
        # 🧠 MARKET-AWARE RUNNER V2 CONTEXT
        # ==========================================================

        try:
            runner_flow = getattr(
                shared_state,
                "latest_flow",
                0
            )

            runner_trend = getattr(
                shared_state,
                "latest_trend",
                "RANGE"
            )

            runner_structure = getattr(
                shared_state,
                "latest_structure_trend",
                "RANGE"
            )

            runner_mode = getattr(
                shared_state,
                "latest_market_mode",
                "ROTATIONAL"
            )

            runner_confidence = getattr(
                shared_state,
                "latest_confidence",
                0
            )

        except Exception:
            runner_flow = 0
            runner_trend = "RANGE"
            runner_structure = "RANGE"
            runner_mode = "ROTATIONAL"
            runner_confidence = 0

        # ----------------------------------------------------------
        # MARKET HEALTH
        # ----------------------------------------------------------

        try:
            runner_board = shared_state.get_market_intelligence()

            runner_health = runner_board.get(
                "trade_health",
                runner_board.get(
                    "momentum_health",
                    50
                )
            )

        except Exception:
            runner_health = 50

        # ----------------------------------------------------------
        # MARKET SUPPORT / PRESSURE
        # ----------------------------------------------------------

        runner_support = 0
        runner_pressure = 0

        if direction == "CE":

            if runner_structure == "UP":
                runner_support += 4
            elif runner_structure == "DOWN":
                runner_pressure += 4

            if runner_trend == "UP":
                runner_support += 2
            elif runner_trend == "DOWN":
                runner_pressure += 2

            if runner_flow > 0:
                runner_support += 2
            elif runner_flow < -4:
                runner_pressure += 2

        else:

            if runner_structure == "DOWN":
                runner_support += 4
            elif runner_structure == "UP":
                runner_pressure += 4

            if runner_trend == "DOWN":
                runner_support += 2
            elif runner_trend == "UP":
                runner_pressure += 2

            if runner_flow < 0:
                runner_support += 2
            elif runner_flow > 4:
                runner_pressure += 2

        if runner_health >= 80:
            runner_support += 2

        elif runner_health <= 35:
            runner_pressure += 3

        if runner_support >= runner_pressure + 4:
            runner_market_state = "SUPPORTIVE"

        elif runner_pressure >= runner_support + 4:
            runner_market_state = "AGAINST"

        else:
            runner_market_state = "MIXED"

        # ----------------------------------------------------------
        # PREMIUM VELOCITY / MFE / PULLBACK
        # ----------------------------------------------------------

        runner_history = trade.get(
            "premium_history",
            []
        )

        runner_velocity = 0.0

        if len(runner_history) >= 3:
            runner_velocity = (
                runner_history[-1]
                -
                runner_history[-3]
            )

        runner_profit = (
            live_premium
            -
            trade["entry_price"]
        )

        # ==========================================================
        # LIVE-CAPTURED MFE — USE THE CORRECT PEAK FOR THIS TRADE
        # ==========================================================
        if trade.get("early_entry", False):
            stored_mfe = trade.get("early_peak_profit", 0.0)
        else:
            stored_mfe = trade.get("normal_peak_profit", 0.0)

        runner_mfe = max(
            stored_mfe,
            runner_profit
        )

        runner_pullback = max(
            0.0,
            runner_mfe - runner_profit
        )

        # IMPORTANT:
        # Defined here so BOTH runner branches can safely use them.

        favorable_velocity = (
            (direction == "CE" and runner_velocity > 1.5)
            or
            (direction == "PE" and runner_velocity < -1.5)
        )

        adverse_velocity = (
            (direction == "CE" and runner_velocity < -1.5)
            or
            (direction == "PE" and runner_velocity > 1.5)
        )

        self.log(
            "MARKET_AWARE",
            f"STATE={runner_market_state} | "
            f"SUP={runner_support} | "
            f"PRESS={runner_pressure} | "
            f"STRUCT={runner_structure} | "
            f"TREND={runner_trend} | "
            f"FLOW={runner_flow:.2f} | "
            f"MODE={runner_mode} | "
            f"CONF={runner_confidence} | "
            f"HEALTH={runner_health} | "
            f"VEL={runner_velocity:.2f} | "
            f"MFE={runner_mfe:.2f} | "
            f"PB={runner_pullback:.2f}"
        )

        # 🎯 TARGET HIT
        # ==========================

        mode = trade.get(
            "mode",
            ""
        )

        conf = trade.get(
            "confidence",
            0
        )

        profit = (
            live_premium
            -
            trade["entry_price"]
        )

        monster_trade = (
            mode in (
                "TRENDING",
                "EXPLOSIVE"
            )
            and conf >= 90
            and profit >= 15
        )

        # ==========================================
        # 🎯 EARLY HUNTER — PAYOFF STATE
        # ==========================================
        if trade.get("early_entry", False):
            trade["early_peak_profit"] = max(
                trade.get("early_peak_profit", 0.0),
                profit
            )

            if (
                not trade.get("early_expansion_armed", False)
                and trade["early_peak_profit"] >= 6
            ):
                trade["early_expansion_armed"] = True

                self.log(
                    "EARLY_HUNTER",
                    f"🚀 EXPANSION ARMED | "
                    f"DIR={direction} | "
                    f"MFE={trade['early_peak_profit']:.2f} | "
                    f"PROFIT={profit:.2f}"
                )

        # ==========================
        # 🧠 MONSTER HEALTH GATE
        # ==========================
        try:
            board = shared_state.get_market_intelligence()
            monster_health = board.get("momentum_health", 0)
            trade_health = board.get("trade_health", monster_health)

            if monster_trade and monster_health < 55:
                self.log(
                    "EXIT",
                    f"☠️ MONSTER DEAD | HEALTH={monster_health} | PROFIT={profit:.2f}"
                )
                monster_trade = False

        except Exception as ex:
            self.log(
                "EXIT",
                f"❌ MONSTER HEALTH CHECK FAIL {ex}"
            )

        if (
            live_premium
            >=
            trade["target"]
        ):

            if (
                trade.get("early_entry", False)
                and trade.get("early_expansion_armed", False)
            ):
                self.log(
                    "EARLY_HUNTER",
                    f"🏃 TARGET PASSED — RUNNER HOLD | "
                    f"PROFIT={profit:.2f} | "
                    f"MFE={trade.get('early_peak_profit', 0.0):.2f}"
                )

                # Do NOT exit at the old fixed target.
                # Runner protection is handled below.
                trade["sl"] = max(
                    trade["sl"],
                    trade["entry_price"] + 1.0
                )

            elif monster_trade:

                self.log(
                    "EXIT",
                    f"🚀 MONSTER TRADE HOLD "
                    f"| MODE={mode} "
                    f"| CONF={conf}"
                )

                trade["sl"] = max(
                    trade["sl"],
                    live_premium - 8
                )

                return None

            if (
                trade.get("early_entry", False)
                and trade.get("early_expansion_armed", False)
            ):
                pass

            else:
                pnl = (
                    live_premium
                    -
                    trade["entry_price"]
                )

                self.log(
                    "EXIT",
                    f"💰 TARGET HIT | "
                f"ENTRY="
                f"{trade['entry_price']} "
                f"EXIT="
                f"{live_premium} "
                f"PNL=+{pnl:.2f}"
            )


                exit_result = self.executor.exit(
                    trade_id=trade["trade_id"],
                    symbol=symbol,
                    side="BUY",
                    qty=65,
                    exit_price=live_premium,
                    reason="TARGET_HIT"
                )

                if not exit_result:
                    self.log(
                        "EXIT",
                        "🚨 TARGET EXIT FAILED — POSITION KEPT ACTIVE"
                    )
                    return None

                self.active_trade = None

                return {

                    "pnl":
                    pnl,

                    "exit_price":
                    live_premium
            }

        # ==========================
        # 🔐 VERIFIED PROFIT LOCK 6 -> 5
        # ==========================

        profit = (
            live_premium
            -
            trade["entry_price"]
        )

        if (
            not trade.get("early_entry", False)
            and not trade.get("profit_lock_armed", False)
            and profit >= 6
        ):
            trade["profit_lock_armed"] = True

            self.log(
                "EXIT",
                f"🔐 PROFIT LOCK ARMED | "
                f"PROFIT={profit:.2f} | LOCK=+5"
            )

        if (
            trade.get("profit_lock_armed", False)
            and profit <= 5
        ):
            pnl = profit

            self.log(
                "EXIT",
                f"🔒 PROFIT LOCK HIT | "
                f"ENTRY={trade['entry_price']} "
                f"EXIT={live_premium} "
                f"PNL={pnl:.2f}"
            )

            exit_result = self.executor.exit(
                trade_id=trade["trade_id"],
                symbol=symbol,
                side="BUY",
                qty=65,
                exit_price=live_premium,
                reason="PROFIT_LOCK_6_5"
            )

            if not exit_result:
                self.log(
                    "EXIT",
                    "🚨 PROFIT LOCK EXIT FAILED — POSITION KEPT ACTIVE"
                )
                return None

            self.active_trade = None

            return {
                "pnl": pnl,
                "exit_price": live_premium
            }

        # ==========================

        # ==========================================================
        # 🧠 MARKET-AWARE RUNNER + INTELLIGENT CONE V2
        # ==========================================================

        profit = (
            live_premium
            -
            trade["entry_price"]
        )

        # ==========================================================
        # EARLY HUNTER RUNNER
        # ==========================================================

        if (
            trade.get("early_entry", False)
            and trade.get("early_expansion_armed", False)
        ):

            trade["trail_started"] = True

            peak = trade.get(
                "early_peak_profit",
                profit
            )

            # Base lock
            if peak < 10:
                lock_profit = 1.0

            elif peak < 15:
                lock_profit = peak - 8.0

            elif peak < 25:
                lock_profit = peak - 10.0

            else:
                lock_profit = peak - 12.0

            # Market breathing
            if runner_market_state == "SUPPORTIVE":
                lock_profit -= 2.0

            elif runner_market_state == "AGAINST":
                lock_profit += 2.0

            # Velocity
            if favorable_velocity:
                lock_profit -= 1.0

            elif adverse_velocity:
                lock_profit += 1.0

            # Pullback protection
            if runner_pullback >= 8:
                lock_profit += 1.5

            elif runner_pullback >= 5:
                lock_profit += 0.75

            lock_profit = max(
                1.0,
                lock_profit
            )

            runner_sl = (
                trade["entry_price"]
                +
                lock_profit
            )

            old_sl = trade["sl"]

            # MONOTONIC SL — NEVER MOVE BACKWARD
            trade["sl"] = max(
                old_sl,
                runner_sl
            )

            if trade["sl"] > old_sl:

                self.log(
                    "MARKET_AWARE",
                    f"🏃 RUNNER V2 | "
                    f"STATE={runner_market_state} | "
                    f"MFE={peak:.2f} | "
                    f"PROFIT={profit:.2f} | "
                    f"VEL={runner_velocity:.2f} | "
                    f"PB={runner_pullback:.2f} | "
                    f"LOCK={lock_profit:+.2f} | "
                    f"SL={trade['sl']:.2f}"
                )

        # ==========================================================
        # NORMAL INTELLIGENT CONE
        # ==========================================================

        elif profit >= 4:

            trade["trail_started"] = True

            if profit < 8:
                cone_gap = 7.0

            elif profit < 12:
                cone_gap = 6.0

            elif profit < 16:
                cone_gap = 5.0

            else:
                cone_gap = 4.5

            # Market breathing
            if runner_market_state == "SUPPORTIVE":
                cone_gap += 1.5

            elif runner_market_state == "AGAINST":
                cone_gap -= 1.5

            # Velocity
            if favorable_velocity:
                cone_gap += 1.0

            elif adverse_velocity:
                cone_gap -= 1.0

            # Pullback
            if runner_pullback >= 8:
                cone_gap -= 1.0

            elif runner_pullback >= 5:
                cone_gap -= 0.5

            # Safe bounds
            cone_gap = max(
                3.5,
                min(9.0, cone_gap)
            )

            cone_sl = (
                live_premium
                -
                cone_gap
            )

            old_sl = trade["sl"]

            # MONOTONIC SL — NEVER MOVE BACKWARD
            trade["sl"] = max(
                old_sl,
                cone_sl
            )

            if trade["sl"] > old_sl:

                self.log(
                    "MARKET_AWARE",
                    f"🍦 CONE V2 | "
                    f"STATE={runner_market_state} | "
                    f"PROFIT={profit:.2f} | "
                    f"GAP={cone_gap:.2f} | "
                    f"VEL={runner_velocity:.2f} | "
                    f"PB={runner_pullback:.2f} | "
                    f"SL={trade['sl']:.2f}"
                )

        # 🧪 FIRST 3-MIN FAIL EXIT
        # ==========================

        ENABLE_FIRST3_FAIL_EXIT = True

        if ENABLE_FIRST3_FAIL_EXIT:

            try:

                premiums = trade.get(
                    "premium_history",
                    []
                )

                mode = trade.get(
                    "mode",
                    ""
                )

                conf = trade.get(
                    "confidence",
                    0
                )

                if (
                    mode in (
                        "TRENDING",
                        "EXPLOSIVE"
                    )
                    and conf >= 90
                    and len(premiums) >= 3
                ):

                    first3_high = max(
                        premiums[:3]
                    )

                    failed_expand = (
                        first3_high
                        <=
                        trade["entry_price"]
                    )

                    if failed_expand:

                        pnl = (
                            live_premium
                            -
                            trade["entry_price"]
                        )

                        self.log(
                            "EXIT",
                            f"🧪 FIRST_3MIN_FAIL_EXIT "
                            f"| ENTRY="
                            f"{trade['entry_price']} "
                            f"| HIGH="
                            f"{first3_high} "
                            f"| EXIT="
                            f"{live_premium} "
                            f"| PNL={pnl:.2f}"
                        )

                        exit_result = self.executor.exit(
                            trade_id=trade["trade_id"],
                            symbol=symbol,
                            side="BUY",
                            qty=65,
                            exit_price=live_premium,
                            reason="FIRST_3MIN_FAIL"
                        )

                        if not exit_result:
                            self.log(
                                "EXIT",
                                "🚨 FIRST3 EXIT FAILED — POSITION KEPT ACTIVE"
                            )
                            return None

                        self.active_trade = None

                        return {
                            "pnl": pnl,
                            "exit_price": live_premium
                        }

            except Exception as ex:

                self.log(
                    "EXIT",
                    f"❌ FIRST3 ERROR {ex}"
                )

        # ==========================
        # ❌ STOP LOSS
        # ==========================

        if (
            live_premium
            >
            trade["sl"]
        ):
            if trade.get("sl_touch_active", False):
                trade["sl_touch_active"] = False
                self.log(
                    "EXIT",
                    "🟢 SL TOUCH RESET"
                )

        if (
            live_premium
            <=
            trade["sl"]
        ):

            # ==========================
            # 🚨 HARD EMERGENCY SL
            # ==========================
            emergency_sl = (
                trade["entry_price"]
                - 10
            )

            if (
                live_premium
                <= emergency_sl
            ):

                pnl = (
                    live_premium
                    -
                    trade["entry_price"]
                )

                self.log(
                    "EXIT",
                    f"🚨 EMERGENCY SL "
                    f"HIT @ "
                    f"{live_premium}"
                )

                exit_result = self.executor.exit(
                    trade_id=trade["trade_id"],
                    symbol=symbol,
                    side="BUY",
                    qty=65,
                    exit_price=live_premium,
                    reason="EMERGENCY_SL"
                )

                if not exit_result:
                    self.log(
                        "EXIT",
                        "🚨 EMERGENCY SL EXIT FAILED — POSITION KEPT ACTIVE"
                    )
                    return None

                self.active_trade = None

                return {
                    "pnl": pnl,
                    "exit_price": live_premium
                }

            else:

                # ==========================
                # 2 CONFIRMATION
                # ==========================
                # EARLY HUNTER: confirmation counter is binary (0/1/2).
                # Never allow forensic noise such as 3/2 or 4/2.
                
                if not trade.get("sl_touch_active", False):
                    trade["sl_touch_active"] = True
                    trade["sl_hits"] = min(
                        trade.get("sl_hits", 0) + 1,
                        2,
                    )

                    self.log(
                        "EXIT",
                        f"🩸 NEW SL TOUCH | HITS={trade['sl_hits']}/2"
                    )
                else:
                    self.log(
                        "EXIT",
                        "🩸 SAME SL TOUCH - IGNORE"
                    )


                try:

                    latest_flow = getattr(
                        shared_state,
                        "latest_flow",
                        0
                    )

                    latest_trend = getattr(
                        shared_state,
                        "latest_trend",
                        "RANGE"
                    )

                    # Raw Dow / StructureEngine trend.
                    # latest_trend above remains Brain ACTIVE trend.
                    latest_structure_trend = getattr(
                        shared_state,
                        "latest_structure_trend",
                        "RANGE"
                    )

                    latest_zone = getattr(
                        shared_state,
                        "latest_zone",
                        "MID"
                    )

                    latest_market_mode = getattr(
                        shared_state,
                        "latest_market_mode",
                        "ROTATIONAL"
                    )

                    latest_confidence = getattr(
                        shared_state,
                        "latest_confidence",
                        0
                    )

                    # NIFTY MARKET STRUCTURE FOR EXIT JUDGE
                    structure_high = getattr(
                        shared_state,
                        "latest_structure_high",
                        None
                    )

                    structure_low = getattr(
                        shared_state,
                        "latest_structure_low",
                        None
                    )

                    confirmed_bos = getattr(
                        shared_state,
                        "last_confirmed_bos_direction",
                        None
                    )

                    confirmed_choch = getattr(
                        shared_state,
                        "last_confirmed_choch_direction",
                        None
                    )

                    # CURRENT NIFTY SPOT / CANDLE TIME
                    nifty_spot = getattr(
                        shared_state,
                        "latest_nifty_spot",
                        None
                    )

                    nifty_time = getattr(
                        shared_state,
                        "latest_nifty_time",
                        None
                    )

                    confirmed_bos_time = getattr(
                        shared_state,
                        "last_confirmed_bos_time",
                        None
                    )

                    confirmed_choch_time = getattr(
                        shared_state,
                        "last_confirmed_choch_time",
                        None
                    )

                    # =====================================
                    # NIFTY STRUCTURE SL SHADOW VERDICT
                    # READ ONLY — DOES NOT CHANGE EXIT
                    # =====================================
                    structure_sl_verdict = "UNKNOWN"

                    try:
                        if (
                            direction == "CE"
                            and nifty_spot is not None
                            and structure_low is not None
                        ):
                            structure_sl_verdict = (
                                "ALIVE"
                                if nifty_spot > structure_low
                                else "BROKEN"
                            )

                        elif (
                            direction == "PE"
                            and nifty_spot is not None
                            and structure_high is not None
                        ):
                            structure_sl_verdict = (
                                "ALIVE"
                                if nifty_spot < structure_high
                                else "BROKEN"
                            )

                    except Exception:
                        structure_sl_verdict = "UNKNOWN"

                    self.log(
                        "STRUCTURE_EXIT",
                        f"DIR={direction} | "
                        f"SPOT={nifty_spot} | "
                        f"NIFTY_TIME={nifty_time} | "
                        f"HIGH={structure_high} | "
                        f"LOW={structure_low} | "
                        f"BOS={confirmed_bos} | "
                        f"BOS_TIME={confirmed_bos_time} | "
                        f"CHOCH={confirmed_choch} | "
                        f"CHOCH_TIME={confirmed_choch_time} | "
                        f"SL_VERDICT={structure_sl_verdict}"
                    )

                    self.log(
                        "FORENSIC_STATE_READ",
                        f"FLOW={latest_flow:.2f} | "
                        f"BRAIN_TREND={latest_trend} | "
                        f"STRUCTURE_TREND={latest_structure_trend} | "
                        f"ZONE={latest_zone} | "
                        f"MODE={latest_market_mode} | "
                        f"CONF={latest_confidence}"
                    )

                except Exception as ex:
                    self.log("EXIT", traceback.format_exc())
                    latest_flow = 0
                    latest_trend = "RANGE"
                    latest_structure_trend = "RANGE"
                    latest_zone = "MID"
                    latest_market_mode = "ROTATIONAL"
                    latest_confidence = 0

                flow_weak = (
                    latest_flow <= 0
                    if direction == "CE"
                    else latest_flow >= 0
                )

                self.log(
                    "EXIT",
                    f"⚠️ SL TOUCH "
                    f"{trade['sl_hits']}/2 "
                    f"| FLOW="
                    f"{latest_flow}"
                )

                # ==========================
                # 🎯 EARLY HUNTER — NIFTY STRUCTURE AUTHORITY
                # ==========================
                # NIFTY structure is the primary truth.
                # If raw NIFTY structure has turned against the active trade
                # while its premium SL is being challenged, do not allow old
                # confirmation/protection layers to keep the trade alive.
                early_hunter_structure_against = (
                    (direction == "CE" and latest_structure_trend == "DOWN")
                    or
                    (direction == "PE" and latest_structure_trend == "UP")
                )

                if early_hunter_structure_against:
                    self.log(
                        "MARKET_MEMORY",
                        f"⚠ STRUCTURE WARNING ONLY | "
                        f"DIR={direction} | "
                        f"NIFTY_STRUCTURE={latest_structure_trend}"
                    )

                    # Structure (BOS/CHOCH) is Market Memory only.
                    # Never force exit.

                # ==========================
                # 🚀 MONSTER SHAKEOUT PROTECTION
                # ==========================
                try:

                    profit = (
                        live_premium
                        -
                        trade["entry_price"]
                    )

                    monster_trade = (
                        trade.get("mode")
                        in (
                            "TRENDING",
                            "EXPLOSIVE"
                        )
                        and
                        trade.get(
                            "confidence",
                            0
                        ) >= 90
                        and
                        profit > 0
                        and
                        trade["sl_hits"] == 1
                    )

                    if monster_trade:

                        # Once cone trailing is active, its SL is final.
                        # Do not allow monster shakeout protection
                        # to reopen a protected winner.
                        if trade.get("trail_started", False):

                            self.log(
                                "EXIT",
                                f"🍦 CONE SL ACTIVE | "
                                f"NO SHAKEOUT SAVE | "
                                f"SL={trade['sl']:.2f} "
                                f"PREMIUM={live_premium:.2f}"
                            )

                        else:

                            self.log(
                                "EXIT",
                                f"🚀 MONSTER SHAKEOUT SAVE "
                                f"| MODE="
                                f"{trade.get('mode')} "
                                f"| PROFIT="
                                f"{profit:.2f}"
                            )

                            # LOSS FIX — preserve genuine first SL touch
                            self.log("EXIT", "🛡️ LOSS FIX | MONSTER SL RESET BLOCKED")

                except Exception as ex:

                    self.log(
                        "EXIT",
                        f"❌ MONSTER SHAKEOUT FAIL "
                        f"{ex}"
                    )

                # ==========================
                # 🚨 THESIS DEAD EXIT
                # ==========================
                # =====================================
                # CANONICAL NIFTY STRUCTURE — THESIS TRUTH
                # =====================================
                # Exit thesis direction must follow the
                # raw NIFTY StructureEngine trend.
                # Brain ACTIVE trend is intentionally NOT
                # authoritative here.
                thesis_dead = (
                    (
                        direction == "CE"
                        and latest_flow <= -8
                        and latest_structure_trend != "UP"
                    )
                    or
                    (
                        direction == "PE"
                        and latest_flow >= 8
                        and latest_structure_trend != "DOWN"
                    )
                )

                # -------------------------
                # TRADE HEALTH AUTHORITY
                # -------------------------
                try:
                    board = shared_state.get_market_intelligence()
                    trade_health = board.get("trade_health", 100)

                    if trade_health <= 25:
                        thesis_dead = True
                        self.log(
                            "EXIT",
                            f"🚨 TRADE HEALTH DEAD | HEALTH={trade_health}"
                        )
                except Exception:
                    pass

                if thesis_dead:
                    self.log(
                        "EXIT",
                        f"🚨 THESIS DEAD EXIT "
                        f"| FLOW={latest_flow}"
                    )
                    trade["sl_hits"] = 2

                
                # ==========================
                # 🟢 ADAPTIVE SOFT HOLD
                # ==========================
                # =====================================
                # CANONICAL NIFTY STRUCTURE — SOFT HOLD
                # =====================================
                soft_hold = (
                    not trade.get("trail_started", False)
                    and trade["sl_hits"] == 1
                    and (
                        (
                            direction == "CE"
                            and latest_flow > 0
                            and latest_structure_trend == "UP"
                        )
                        or
                        (
                            direction == "PE"
                            and latest_flow < 0
                            and latest_structure_trend == "DOWN"
                        )
                    )
                )

                if soft_hold:
                    self.log(
                        "EXIT",
                        f"🟢 SOFT HOLD | FLOW={latest_flow} | WAIT NEXT CANDLE"
                    )
                    return None

                allow_flow_reset = False


                # ==========================
                # FLOW + STRUCTURE + TREND
                # ==========================
                try:
                    direction_ok = (
                        (direction == "CE" and latest_flow > 0)
                        or
                        (direction == "PE" and latest_flow < 0)
                    )

                    # Canonical NIFTY structure confirmation.
                    trend_ok = (
                        (direction == "CE" and latest_structure_trend == "UP")
                        or
                        (direction == "PE" and latest_structure_trend == "DOWN")
                    )

                    structure_ok = True

                    if "premium_history" in trade:
                        ph = trade["premium_history"]

                        if len(ph) >= 3:

                            # last 3 premium candles
                            p1 = ph[-3]
                            p2 = ph[-2]
                            p3 = ph[-1]

                            if (
                                direction == "CE"
                                and
                                p3 < p2 < p1
                            ):
                                structure_ok = False

                            if (
                                direction == "PE"
                                and
                                p3 > p2 > p1
                            ):
                                structure_ok = False

                    mode_ok = (
                        latest_market_mode in (
                            "TRENDING",
                            "EXPLOSIVE",
                            "BALANCED"
                        )
                    )

                    confidence_ok = (
                        latest_confidence >= 70
                    )

                    allow_flow_reset = (
                        direction_ok
                        and
                        trend_ok
                        and
                        structure_ok
                        and
                        mode_ok
                        and
                        confidence_ok
                    )

                except Exception:
                    allow_flow_reset = False

        # DISABLED_RESET_FORENSIC                 if not flow_weak and allow_flow_reset:
        # DISABLED_RESET_FORENSIC 
        # DISABLED_RESET_FORENSIC                     self.log(
        # DISABLED_RESET_FORENSIC                         "EXIT",
        # DISABLED_RESET_FORENSIC                         "🟢 FLOW+STRUCTURE "
        # DISABLED_RESET_FORENSIC                         "RESET SL COUNT"
        # DISABLED_RESET_FORENSIC                     )
        # DISABLED_RESET_FORENSIC 
        # DISABLED_RESET_FORENSIC                     trade["sl_hits"] = 0
        # DISABLED_RESET_FORENSIC                     return None

                # ==========================
                # SOFT SL FORENSIC TAG ONLY
                # ==========================
                try:

                    soft_sl_eligible = (
                        allow_flow_reset
                        and
                        not thesis_dead
                        and
                        trade["sl_hits"] >= 1
                    )

                    if soft_sl_eligible:
                        self.log(
                            "EXIT",
                            "🧠 SOFT_SL_ELIGIBLE = YES"
                        )
                    else:
                        self.log(
                            "EXIT",
                            "🧠 HARD_EXIT_ONLY"
                        )

                except Exception:
                    pass

                # ==========================
                # 🩺 DOCTOR EXIT JUDGE
                # ==========================
                board = shared_state.get_market_intelligence()
                trade_health = board.get(
                    "trade_health",
                    board.get("momentum_health", 100),
                )

                if trade_health <= 35:
                    doctor_allow_exit = True
                elif trade["sl_hits"] >= 2:
                    doctor_allow_exit = True
                elif thesis_dead and trade_health < 70:
                    doctor_allow_exit = True
                else:
                    doctor_allow_exit = False


                try:
                    hybrid_decision = self.hybrid_judge.decide(
                        trade=trade,
                        latest_flow=latest_flow,
                        latest_trend=latest_trend,
                        latest_structure_trend=latest_structure_trend,
                        latest_market_mode=latest_market_mode,
                        latest_confidence=latest_confidence,
                        structure_ok=structure_ok,
                        thesis_dead=thesis_dead,
                        soft_sl_eligible=soft_sl_eligible,
                    )

                    self.log(
                        "HYBRID",
                        f"🩺 DECISION={hybrid_decision}"
                    )

                    # HYBRID may protect only the FIRST SL touch.
                    # Once 2/2 is confirmed (including EARLY HUNTER forced
                    # confirmation), it cannot veto the confirmed SL exit.
                    #
                    # EARLY HUNTER STRUCTURE AUTHORITY:
                    # NIFTY raw structure has priority when it is already
                    # against the active trade at the SL touch.
                    structure_authority_against = (
                        (direction == "CE" and latest_structure_trend == "DOWN")
                        or
                        (direction == "PE" and latest_structure_trend == "UP")
                    )

                    if structure_authority_against:
                        self.log(
                            "HYBRID",
                            f"🚨 STRUCTURE AUTHORITY | "
                            f"DIR={direction} | "
                            f"NIFTY_STRUCTURE={latest_structure_trend} | "
                            f"HYBRID_PROTECTION=BLOCKED"
                        )

                        doctor_allow_exit = True

                    elif (
                        hybrid_decision == "HOLD"
                        and trade["sl_hits"] < 2
                    ):
                        doctor_allow_exit = False

                except Exception as ex:
                    self.log(
                        "HYBRID",
                        f"❌ HYBRID ERROR {ex}"
                    )

                if (
                    not trade.get("trail_started", False)
                    and not structure_authority_against
                    and trade["sl_hits"] == 1
                ):
                    doctor_allow_exit = False

                    self.log(
                        "DOCTOR",
                        "🩺 DOCTOR: HOLD (SOFT SL)"
                    )

                try:
                    # ==========================================================
                    # 🏆 WINNER PROTECTION
                    # Runner V2 has already started and current profit is positive.
                    # A confirmed SL touch must bank the protected winner.
                    # ==========================================================
                    protected_winner = (
                        trade.get("trail_started", False)
                        and profit > 0
                        and trade["sl_hits"] >= 1
                    )

                    if protected_winner:
                        doctor_allow_exit = True
                        self.log(
                            "DOCTOR",
                            f"🏆 WINNER PROTECTION | "
                            f"PROFIT={profit:.2f} | "
                            f"MFE={trade.get('early_peak_profit', 0.0):.2f} | "
                            f"SL_HITS={trade['sl_hits']} | "
                            f"DOCTOR=EXIT"
                        )

                    chief = self.chief.decide(
                        brain=None,
                        hybrid="EXIT" if doctor_allow_exit else "HOLD",
                        momentum=None,
                        flow=None,
                        confidence=latest_confidence,
                    )

                    self.log(
                        "FORENSIC_EXIT",
                        f"DIR={direction} | "
                        f"FLOW={latest_flow:.2f} | "
                        f"TREND={latest_trend} | "
                        f"MODE={latest_market_mode} | "
                        f"CONF={latest_confidence} | "
                        f"STRUCTURE={structure_ok} | "
                        f"THESIS_DEAD={thesis_dead} | "
                        f"HEALTH={trade_health} | "
                        f"DOCTOR={'EXIT' if doctor_allow_exit else 'HOLD'}"
                    )

                    self.log(
                        "CHIEF",
                        f"👀 SHADOW={chief}"
                    )

                except Exception as ex:
                    self.log(
                        "CHIEF",
                        f"❌ CHIEF ERROR {ex}"
                    )

                if not doctor_allow_exit:
                    return None

            pnl = (
                live_premium
                -
                trade["entry_price"]
            )

            self.log(
                "EXIT",
                f"❌ SL HIT | "
                f"ENTRY="
                f"{trade['entry_price']} "
                f"EXIT="
                f"{live_premium} "
                f"PNL={pnl:.2f}"
            )

            self.observer.register_sl(
                direction=direction,

                sl_price=
                trade["sl"],

                current_price=
                live_premium,

                confidence=
                trade.get("confidence"),

                market_mode=
                trade.get("mode"),

                entry_price=
                trade.get("entry_price"),

                sl_hits=
                trade.get("sl_hits"),

                trade_id=
                trade.get("trade_id"),

                symbol=
                trade.get("symbol"),

                latest_flow=
                latest_flow,

                latest_trend=
                latest_trend,

                latest_zone=
                latest_zone,

                latest_market_mode=
                latest_market_mode,

                latest_confidence=
                latest_confidence,

                premium_history=
                trade.get("premium_history", [])
            )

            exit_result = self.executor.exit(
                trade_id=trade["trade_id"],
                symbol=symbol,
                side="BUY",
                qty=65,
                exit_price=live_premium,
                reason="SL_HIT"
            )

            if not exit_result:
                self.log(
                    "EXIT",
                    "🚨 SL EXIT FAILED — POSITION KEPT ACTIVE"
                )
                return None

            self.active_trade = None

            return {

                "pnl":
                pnl,

                "exit_price":
                live_premium
            }

        else:

            # recovered
            trade["sl_touch_active"] = False
            trade["sl_hits"] = 0

        return None
