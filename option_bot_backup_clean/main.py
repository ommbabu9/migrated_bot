# 🚀 FINAL SNIPER BOT (CLEAN & STABLE)
# Jai Jagannath 🙏

import time
from datetime import datetime
import pytz

from option_bot.brain.brain_controller import BrainController
from option_bot.utils.market_time import is_market_open
from option_bot.token_manager import get_kite
from option_bot.execution.executor_factory import get_executor
from option_bot.risk.global_position_manager import GlobalPositionManager
from option_bot.selection.option_selector import select_option
from option_bot.engine.labour_engine import LabourEngine
from option_bot.runtime.trade_limiter import can_trade
from option_bot.runtime import shared_state

IST = pytz.timezone("Asia/Kolkata")


def log(tag, msg):
    ts = datetime.now(IST).strftime("%H:%M:%S")
    print(f"[{ts}] [{tag}] {msg}", flush=True)


# 🔐 INIT
get_kite()

executor = get_executor()
global_pm = GlobalPositionManager(log, executor)

labour = LabourEngine(log)
labour.global_pm = global_pm
labour.executor = executor

# ✅ CALLBACK FIX
global_pm.register_engine_callback("LABOUR", labour.update_after_exit)

brain = BrainController(log)

log("SYSTEM", "🚀 SNIPER BOT STARTED")


# 📊 STATE
ce_option, pe_option = None, None
last_strike_time = 0
last_price = None

candle_open = candle_high = candle_low = None
candle_start_time = None

flow_buffer = []
candles = []


# 🔁 MAIN LOOP
while True:
    try:

        # ⛔ Market closed
        if not is_market_open():
            log("MARKET", "closed")
            time.sleep(3)
            continue

        limit_blocked = not can_trade()

        # 🔄 Strike update
        if not global_pm.has_position():
            if time.time() - last_strike_time > 60:
                ce_option = select_option("CE")
                pe_option = select_option("PE")
                last_strike_time = time.time()
                log("OPTION", "Updated strikes")

        if not ce_option or not pe_option:
            time.sleep(1)
            continue

        # 💰 Price fetch
        ce_price = executor.ltp(ce_option["symbol"])
        pe_price = executor.ltp(pe_option["symbol"])

        if ce_price is None or pe_price is None:
            time.sleep(1)
            continue

        price = ce_price - pe_price

        # 🧠 FLOW
        if last_price is None:
            last_price = price
            continue

        flow = price - last_price
        last_price = price

        flow_buffer.append(flow)

        now = datetime.now(IST)

        # 🕯️ candle init
        if candle_start_time is None:
            candle_start_time = now
            candle_open = candle_high = candle_low = price

        candle_high = max(candle_high, price)
        candle_low = min(candle_low, price)

        # ⏱️ 1 MIN CANDLE COMPLETE
        if (now - candle_start_time).total_seconds() >= 60:

            candle_flow = sum(flow_buffer)
            flow_buffer.clear()

            shared_state.latest_flow = candle_flow

            t = now.strftime("%H:%M")

            log("FLOW_1M", round(candle_flow, 2))
            log("CANDLE", f"O:{candle_open} H:{candle_high} L:{candle_low} C:{price}")

            candle = {
                "open": candle_open,
                "high": candle_high,
                "low": candle_low,
                "close": price
            }

            candles.append(candle)
            if len(candles) > 20:
                candles.pop(0)

            # 🧠 BRAIN (GOLD WINDOW)
            decision = None
            if "09:45" <= t <= "10:15":
                decision = brain.on_candle(candle, candle_flow)

            log("BRAIN", decision)

            # 🎯 ENTRY
            if decision and not limit_blocked and not global_pm.has_position():

                symbol = ce_option["symbol"] if decision["direction"] == "CE" else pe_option["symbol"]

                entry_price = executor.ltp(symbol)

                log("ENTRY", f"🎯 {decision['direction']} | SYMBOL={symbol} | ENTRY={entry_price}")

                labour.on_signal({
                    "direction": decision["direction"],
                    "symbol": symbol,
                    "entry_price": entry_price
                })

            # 🔄 reset candle
            candle_start_time = now
            candle_open = candle_high = candle_low = price

        # 📉 Manage position
        if global_pm.has_position():
            live_price = executor.ltp(global_pm.position["symbol"])
            global_pm.on_price(live_price)

        time.sleep(0.5)

    except Exception as e:
        log("ERROR", e)
        time.sleep(2)
