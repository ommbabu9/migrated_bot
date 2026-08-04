from option_bot.runtime import shared_state
from option_bot.runtime.shared_cache.cache_io import save_cache
from option_bot.runtime.shared_cache.option_cache_builder import build_symbols
# 🚀 FLOW + CANDLE COMBINED LOGGER (PRODUCTION-GRADE CHIP-FIXED)
# Jai Jagannath 🙏

import json
import time
import os
import csv
import sys
from datetime import datetime, date
import pytz

from option_bot.token_manager import get_kite
from option_bot.utils.market_time import is_market_open
from option_bot.utils.spot_price import get_nifty_price
from option_bot.utils.live_ticks import start_websocket, get_live_price, subscribe_tokens
from option_bot.selection.option_selector import load_instruments
from option_bot.utils.instrument_map import get_symbol_token_map

kite = get_kite()

start_websocket(lambda tag, msg: print(f"[{tag}] {msg}"))

IST = pytz.timezone("Asia/Kolkata")

# ===== FORENSIC SESSION MARKER =====
_SESSION_NOW = datetime.now(IST)
SESSION_DATE = _SESSION_NOW.strftime("%Y-%m-%d")
RUN_ID = _SESSION_NOW.strftime("%Y%m%d_%H%M%S")
print(
    f"========== LOGGER SESSION START | "
    f"DATE={SESSION_DATE} | RUN_ID={RUN_ID} | "
    f"PID={os.getpid()} ==========",
    flush=True
)
# ===================================

SYMBOL_CE = None
SYMBOL_PE = None

CE_KEY = None
PE_KEY = None

CSV_FILE = f"option_bot/logs/combined_{datetime.now(IST).strftime('%Y-%m-%d')}.csv"

last_price = None

# 🕯️ candle
candle_open = candle_high = candle_low = None
candle_start = None

# 🌊 flow
flow_sum = 0

# ⏱️ Dual-speed throttling helper
last_matrix_fetch_time = 0
previous_instrument_keys = set()

# Dynamic Expiry tracking cache
cached_expiry_date = None
last_expiry_check_day = None


def get_current_expiry_date(now_dt):
    """Dynamically finds the nearest upcoming NIFTY option expiry date matching core types"""
    global cached_expiry_date, last_expiry_check_day
    today = now_dt.date()
    
    if cached_expiry_date and last_expiry_check_day == today:
        return cached_expiry_date
        
    try:
        instruments = load_instruments()
        nifty_expiries = sorted(list(set([
            i["expiry"] for i in instruments 
            if i["name"] == "NIFTY" and i.get("expiry")
        ])))
        
        for exp in nifty_expiries:
            if isinstance(exp, str):
                exp_date = datetime.strptime(exp, "%Y-%m-%d").date()
            elif isinstance(exp, (date, datetime)):
                exp_date = exp if isinstance(exp, date) else exp.date()
            else:
                continue
                
            if exp_date >= today:
                cached_expiry_date = exp
                last_expiry_check_day = today
                return cached_expiry_date
    except Exception as e:
        print(f"⚠️ EXPIRY AUTO-DETECTION FAILED: {e}")
    
    return now_dt.strftime("%Y-%m-%d")


def save_row(row):
    try:
        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                row["time"],
                row["open"],
                row["high"],
                row["low"],
                row["close"],
                row["flow"]
            ])
    except Exception as e:
        print("CSV ERROR:", e)


print("🚀 COMBINED LOGGER STARTED WITH FIXED NESTED MATRIX PIPELINE\n")


while True:
    try:
        if not is_market_open():
            print("⏸ MARKET CLOSED - LOGGER PAUSED")

            SYMBOL_CE = None
            SYMBOL_PE = None
            CE_KEY = None
            PE_KEY = None

            candle_start = None
            last_price = None
            flow_sum = 0
            last_matrix_fetch_time = 0

            time.sleep(5)
            continue

        now = datetime.now(IST)
        now_ts = time.time()

        # 🔄 OPTION SELECT
        if SYMBOL_CE is None or SYMBOL_PE is None:
            try:
                from option_bot.selection.option_selector import select_option

                ce = select_option("CE")
                pe = select_option("PE")

                SYMBOL_CE = ce["symbol"]
                SYMBOL_PE = pe["symbol"]

                CE_KEY = f"NFO:{SYMBOL_CE}"
                PE_KEY = f"NFO:{SYMBOL_PE}"

                print(f"🎯 SELECTED → CE:{SYMBOL_CE} | PE:{SYMBOL_PE}")
                print("✅ OPTION SELECTED")

                # 🔥 RESET STATE AFTER MODE SWITCH
                candle_start = None
                candle_open = candle_high = candle_low = None
                flow_sum = 0
                last_price = None
                last_matrix_fetch_time = 0

                print("🔄 LOGGER STATE RESET")

            except Exception as e:
                print(f"⚠️ OPTION SELECT FAIL: {e}")

                # safe startup wait
                SYMBOL_CE = None
                SYMBOL_PE = None
                CE_KEY = None
                PE_KEY = None

                time.sleep(2)
                pass

        # 🔥 HIGH-INTEGRITY NESTED 22-CONTRACT MATRIX SNAPSHOT
        try:
            # FAST STREAM: Spot price loops at 1-sec for accurate Candle/Flow calculation
            spot = get_live_price()
            if spot is None:
                spot = get_nifty_price()
            price = float(spot)

            # OPTIMIZED BATCH FETCH: 22-strike matrix updates every 3 seconds
            if now_ts - last_matrix_fetch_time >= 3.0:
                last_matrix_fetch_time = now_ts
                
                expiry_obj = get_current_expiry_date(now)
                atm_strike = round(price / 50) * 50
                
                # Dynamic generation of 22 strikes around ATM
                # Dynamic generation of 22 strikes around ATM
                instrument_keys = build_symbols(atm_strike, expiry_obj)
                token_map = get_symbol_token_map()
                tokens = [token_map[s] for s in instrument_keys if s in token_map]
                subscribe_tokens(tokens)
                print(f'[WS] TOKENS={len(tokens)} SYMBOLS={len(instrument_keys)}')
                # Force inject current actively selected keys into the batch pool to ensure zero data drops
                if CE_KEY and CE_KEY not in instrument_keys: instrument_keys.append(CE_KEY)
                if PE_KEY and PE_KEY not in instrument_keys: instrument_keys.append(PE_KEY)
                
                if instrument_keys:
                    raw_quotes = kite.quote(instrument_keys)
                    
                    ai_cache_snapshot = {}
                    missing_tokens_count = 0
                    
                    # Structuring nested dictionaries for OptionChainObserver V1 compatibility
                    for token in instrument_keys:
                        if token in raw_quotes and raw_quotes[token]:
                            quote_data = raw_quotes[token]
                            ai_cache_snapshot[token] = {
                                "last_price": quote_data.get("last_price", 0.0),
                                "oi": quote_data.get("oi", 0),
                                "volume": quote_data.get("volume", 0)
                            }
                        else:
                            missing_tokens_count += 1
                            ai_cache_snapshot[token] = {"last_price": 0.0, "oi": 0, "volume": 0}
                    
                    # Metadata tracking parameters injected safely without hitting the token strings
                    ai_cache_snapshot["spot"] = price
                    ai_cache_snapshot["expiry"] = expiry_obj.strftime("%Y-%m-%d") if hasattr(expiry_obj, "strftime") else str(expiry_obj)
                    ai_cache_snapshot["ce_symbol"] = SYMBOL_CE
                    ai_cache_snapshot["pe_symbol"] = SYMBOL_PE
                    ai_cache_snapshot["timestamp"] = now.strftime("%Y-%m-%d %H:%M:%S")
                    
                    # FIXED BUG 1: Omitted the top-level string overwrite that caused dict-to-float pollution.
                    
                    # Atomic cache state sync
                    shared_state.live_option_cache = ai_cache_snapshot
                    shared_state.live_option_timestamp = now
                    save_cache(ai_cache_snapshot)
                    
                    if missing_tokens_count > 0:
                        print(f"⚠️ [OPTION_CACHE] MISSING_TOKENS={missing_tokens_count} | EXPECTED={len(instrument_keys)}")

            # Fallback layout context structure to shield booting systems
            if not getattr(shared_state, 'live_option_cache', None):
                shared_state.live_option_cache = {"spot": price, "ce_symbol": SYMBOL_CE, "pe_symbol": SYMBOL_PE}

        except Exception as e:
            print("⏸ Waiting price matrix...", e)
            time.sleep(1)
            continue

        # 🌊 FLOW
        if last_price is not None:
            flow = price - last_price
            flow_sum += flow
        else:
            flow = 0

        last_price = price

        # 🕯️ INIT
        if candle_start is None:
            candle_start = now
            candle_open = candle_high = candle_low = price

        candle_high = max(candle_high, price)
        candle_low = min(candle_low, price)

        # ⏱️ 1 MIN CANDLE
        if (now - candle_start).total_seconds() >= 60:

            t = now.strftime("%H:%M")
            
            # FIXED BUG 2: Dynamic precise scanning count of valid token objects
            actual_matrix_size = sum(1 for k in shared_state.live_option_cache if k.startswith("NFO:"))

            # 🔥 HIGH-PRECISION REFRESH LAYOUT
            sys.stdout.write(
                f"[{t}] [SRC=NIFTY] [CANDLE] O:{candle_open:.2f} H:{candle_high:.2f} L:{candle_low:.2f} C:{price:.2f} [FLOW] {round(flow_sum,2)} | 📊 MATRIX={actual_matrix_size}\n"
            )
            sys.stdout.flush()

            save_row({
                "time": t,
                "open": candle_open,
                "high": candle_high,
                "low": candle_low,
                "close": price,
                "flow": round(flow_sum, 2)
            })

            shared_state.live_market_snapshot = {
                "time": t,
                "spot": price,
                "open": candle_open,
                "high": candle_high,
                "low": candle_low,
                "close": price,
                "flow": round(flow_sum, 2),
            }

            candle_start = now
            candle_open = candle_high = candle_low = price
            flow_sum = 0

        # 🔥 SPEED CONTROLLER (Loop timing strictly locked at 1 second)
        time.sleep(1)

    except Exception as e:
        print("ERROR:", e)
        time.sleep(1)
