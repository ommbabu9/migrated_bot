# option_bot/engine/_verify_afternoon_engine.py
# VERIFY AFTERNOON CONTINUATION ENGINE
# Backtest-style candle feeder
# Jai Jagannath 🙏

from datetime import datetime, time
from collections import defaultdict

from option_bot.engine.afternoon_continuation_engine import AfternoonContinuationEngine
from option_bot.data.backtest.candle_loader import load_1m_candles

CSV_PATH = "option_bot/data/backtest/nifty_1m/nifty_1m_6months.csv"

AFTERNOON_START = time(13, 30)
AFTERNOON_END   = time(14, 45)


def run_verify():

    candles = load_1m_candles(CSV_PATH)

    by_day = defaultdict(list)
    for c in candles:
        by_day[c["time"].date()].append(c)

    total_pnl = 0
    trade_days = 0

    print("\n🔍 VERIFY AFTERNOON ENGINE (DRY RUN)")
    print("-" * 70)

    for day, data in by_day.items():

        engine = AfternoonContinuationEngine()

        # ⚠️ IMPORTANT
        # Backtest showed afternoon works when morning = TREND or FAILED_MOVE
        morning_type = "FAILED_MOVE"

        position = None

        for c in data:
            t = c["time"].time()
            spot = c["close"]

            # ---- ENTRY ----
            if position is None:
                decision = engine.on_candle(c["time"], spot, morning_type)
                if decision:
                    position = {
                        "side": decision,
                        "entry": spot
                    }

            # ---- EXIT ----
            if position:
                pnl = engine.should_exit(
                    position["side"],
                    position["entry"],
                    spot
                )
                if pnl is not None:
                    total_pnl += pnl
                    trade_days += 1
                    position = None
                    break   # one trade per day (same as backtest)

    print("-" * 70)
    print(f"ENGINE TRADE DAYS : {trade_days}")
    print(f"ENGINE TOTAL PNL  : {total_pnl}")


if __name__ == "__main__":
    run_verify()
