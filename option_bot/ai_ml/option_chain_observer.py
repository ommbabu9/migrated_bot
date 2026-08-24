import csv
import time
from datetime import datetime

from option_bot.token_manager import get_kite
from option_bot.selection.option_selector import load_instruments
from option_bot.ai_ml.option_chain_analyzer import OptionChainAnalyzer
import option_bot.runtime.shared_state as shared_state
from option_bot.runtime import shared_state
remember_option_chain = shared_state.remember_option_chain


class OptionChainObserver:

    def __init__(self):
        self.kite = get_kite()
        self.analyzer = OptionChainAnalyzer()

    def round_to_50(self, spot):
        return round(float(spot) / 50) * 50

    def get_live_spot(self):

        snap = getattr(shared_state, "live_market_snapshot", None)

        if snap and snap.get("spot") is not None:
            print(f"📦 SHARED SPOT={snap['spot']}")
            return snap["spot"]

        try:
            quote = self.kite.ltp(
                ["NSE:NIFTY 50"]
            )

            spot = quote[
                "NSE:NIFTY 50"
            ]["last_price"]

            print(
                f"📈 LIVE SPOT={spot}"
            )

            return spot

        except Exception as e:

            print(
                f"❌ SPOT ERROR: {e}"
            )

            return None

    def build_strikes(
        self,
        center,
        depth=5
    ):
        strikes = []

        for i in range(
            -depth,
            depth + 1
        ):
            strikes.append(
                center + (i * 50)
            )

        return strikes

    
    def build_symbols(
        self,
        strikes,
        expiry
    ):
        from datetime import datetime

        if isinstance(expiry, str):
            expiry = datetime.strptime(
                expiry,
                "%Y-%m-%d"
            ).date()

        instruments = load_instruments()

        symbols = []

        for strike in strikes:
            for opt_type in ["CE", "PE"]:
                match = next(
                    (
                        i for i in instruments
                        if i["name"] == "NIFTY"
                        and i["instrument_type"] == opt_type
                        and i["expiry"] == expiry
                        and i["strike"] == float(strike)
                    ),
                    None
                )

                if match:
                    symbols.append("NFO:" + match["tradingsymbol"])

        return symbols

    def fetch_chain(
        self,
        spot,
        expiry
    ):

        center = self.round_to_50(
            spot
        )

        strikes = self.build_strikes(
            center
        )

        print(f"[DEBUG] expiry={expiry!r} type={type(expiry)}")
        symbols = self.build_symbols(
            strikes,
            expiry
        )
        print(f"[DEBUG] symbols={len(symbols)}")

        try:
            # Try to load from JSON cache first
            from option_bot.runtime.shared_cache.cache_io import load_cache
            cache = load_cache()
            
            # Fallback to shared_state if JSON cache is empty
            if not cache:
                cache = getattr(shared_state, "live_option_cache", {})

            missing = [
                s for s in symbols
                if s not in cache
            ]

            print(
                f"[OPTION_CACHE] "
                f"CACHE={len(cache)} "
                f"REQUIRED={len(symbols)} "
                f"MISSING={len(missing)}"
            )

            data = {}

            if missing:
                data.update(
                    self.kite.quote(missing)
                )

            for s in symbols:
                if s in cache:
                    data[s] = dict(cache[s])

        except Exception as e:

            print(f"❌ QUOTE ERROR: {e}")
            import traceback
            traceback.print_exc()

            return None

        rows = []

        for i, strike in enumerate(strikes):

            if (i * 2 + 1) >= len(symbols):
                print(f"[OPTION_CHAIN] SKIP STRIKE={strike}")
                continue

            ce_symbol = symbols[i * 2]
            pe_symbol = symbols[i * 2 + 1]

            ce_price = data.get(
                ce_symbol,
                {}
            ).get(
                "last_price",
                0
            )

            pe_price = data.get(
                pe_symbol,
                {}
            ).get(
                "last_price",
                0
            )

            ce_data = data.get(ce_symbol, {})
            pe_data = data.get(pe_symbol, {})

            print(
                f"[OI_DEBUG] "
                f"CE={ce_symbol} OI={ce_data.get('oi')} "
                f"PE={pe_symbol} OI={pe_data.get('oi')}"
            )

            rows.append({
                "strike": strike,
                "ce": ce_price,
                "pe": pe_price,
                "ce_oi": ce_data.get("oi", 0),
                "pe_oi": pe_data.get("oi", 0),
                "ce_volume": ce_data.get("volume", 0),
                "pe_volume": pe_data.get("volume", 0)
            })

        analysis = self.analyzer.analyze(rows, spot=spot)
        print("[TACTICAL_DEBUG] LIVE_SPOT={} TACTICAL_SUPPORT={} TACTICAL_RESISTANCE={} DIST_S={} DIST_R={}".format(spot, analysis.get("tactical_support"), analysis.get("tactical_resistance"), analysis.get("dist_to_support"), analysis.get("dist_to_resistance")))

        # SAVE FULL OPTION CHAIN SNAPSHOT (1-minute)
        try:
            import csv
            from pathlib import Path

            file_path = Path("option_bot/logs/option_chain_summary.csv")
            file_exists = file_path.exists()

            with file_path.open("a", newline="") as f:
                writer = csv.writer(f)

                if not file_exists:
                    writer.writerow([
                        "time",
                        "spot",
                        "center_strike",
                        "strike",
                        "ce_price",
                        "pe_price",
                        "ce_oi",
                        "pe_oi",
                        "ce_volume",
                        "pe_volume"
                    ])

                for row in rows:
                    writer.writerow([
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        spot,
                        center,
                        row["strike"],
                        row["ce"],
                        row["pe"],
                        row["ce_oi"],
                        row["pe_oi"],
                        row["ce_volume"],
                        row["pe_volume"]
                    ])

        except Exception as e:
            print(f"[OPTION_CHAIN_SAVE] ERROR: {e}")

        # Share latest institutional analysis with BrainController
        shared_state.last_option_chain_analysis = {
    "spot": spot,
    "center": center,
    "rows": rows,
    "analysis": analysis,
}
        print(f"[OC_READY] analysis={analysis}")

        print("\n===== OPTION CHAIN ANALYSIS =====")
        for k, v in analysis.items():
            print(f"{k}: {v}")

        snapshot = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "spot": spot,
            "expiry": expiry,
            "analysis": analysis
        }

        remember_option_chain(snapshot)

        shared_state.update_market_intelligence(
            spot=spot,
            pcr=analysis.get("pcr"),
            call_oi=analysis.get("call_oi"),
            put_oi=analysis.get("put_oi"),
            support=analysis.get("support"),
            resistance=analysis.get("resistance"),
            oc_score=shared_state.get_option_chain_score(),
            market_bias=analysis.get("market_bias"),
            market_bias_score=analysis.get("market_bias_score"),
            dominant_side=analysis.get("dominant_side"),
            oi_imbalance=analysis.get("oi_imbalance"),
            put_call_ratio_raw=analysis.get("put_call_ratio_raw")
        )

        import option_bot.runtime.shared_state as ss
        print(f"[OC_DEBUG] MODULE={id(ss)} LIST={id(ss.option_chain_memory)} LEN={len(ss.option_chain_memory)}")

        print(f"[DEBUG_OBSERVER] ID={id(shared_state.option_chain_memory)} LEN={len(shared_state.option_chain_memory)} LAST={shared_state.option_chain_memory[-1]['time']}")

        try:
            import csv
            from pathlib import Path

            # ===== DISABLED: duplicate summary writer (kept for rollback) =====
            #             log_file = Path("option_bot/logs/option_chain_memory.csv")
            #             write_header = not log_file.exists()
            # 
            #             with log_file.open("a", newline="") as f:
            #                 w = csv.writer(f)
            # 
            #                 if write_header:
            #                     w.writerow([
            #                         "time",
            #                         "spot",
            #                         "expiry",
            #                         "pcr",
            #                         "snapshot_no"
            #                     ])
            # 
            #                 w.writerow([
            #                     snapshot["time"],
            #                     spot,
            #                     expiry,
            #                     analysis.get("pcr"),
            #                     len(shared_state.option_chain_memory)
            #                 ])
            # 
        except Exception as e:
            print(f"[OPTION_CHAIN_CSV] ERROR {e}")


        try:
            total = len(shared_state.option_chain_memory)
            print(
                f"[OPTION_CHAIN_MEMORY] "
                f"SNAPSHOTS={total} "
                f"TIME={snapshot['time']} "
                f"SPOT={spot} "
                f"PCR={analysis.get('pcr')} "
                f"EXPIRY={expiry}"
            )
        except Exception as e:
            print(f"[OPTION_CHAIN_MEMORY] ERROR {e}")

        return {
            "spot": spot,
            "center": center,
            "rows": rows,
            "analysis": analysis
        }

    def save_snapshot(
        self,
        trade_id,
        symbol,
        brain_conf,
        market_mode,
        spot,
        expiry
    ):

        result = self.fetch_chain(
            spot=spot,
            expiry=expiry
        )

        if not result:
            return

        file_path = (
            
"option_bot/logs/replay_option_chain_memory.csv"
            if symbol.startswith("REPLAY")
            else
            "option_bot/logs/option_chain_memory.csv"

        )

        try:
            with open(
                file_path,
                "r"
            ):
                file_exists = True

        except:
            file_exists = False

        with open(
            file_path,
            "a",
            newline=""
        ) as f:

            writer = csv.writer(f)

            if not file_exists:

                writer.writerow([
                    "time",
                    "trade_id",
                    "symbol",
                    "brain_conf",
                    "market_mode",
                    "spot",
                    "center_strike",
                    "strike",
                    "ce_price",
                    "pe_price",
                    "ce_oi",
                    "pe_oi",
                    "ce_volume",
                    "pe_volume"
                ])

            for row in result["rows"]:

                writer.writerow([
                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                    trade_id,
                    symbol,
                    brain_conf,
                    market_mode,
                    result["spot"],
                    result["center"],
                    row["strike"],
                    row["ce"],
                    row["pe"],
                    row["ce_oi"],
                    row["pe_oi"],
                    row["ce_volume"],
                    row["pe_volume"]
                ])

        print(
            f"✅ SNAPSHOT SAVED | "
            f"SPOT={spot} | "
            f"CENTER={result['center']}"
        )

    def observe_trade(
        self,
        trade_id,
        symbol,
        brain_conf,
        market_mode,
        spot=None,
        expiry=None,
        minutes=2
    ):

        # AUTO EXTRACT EXPIRY FROM SYMBOL
        if not expiry and symbol.startswith("NIFTY"):
            try:
                expiry = symbol.replace("NIFTY", "")[:5]
                print(
                    f"🧠 AUTO EXPIRY = {expiry}"
                )
            except Exception as e:
                print(
                    f"❌ EXPIRY PARSE ERROR: {e}"
                )
                expiry = "26519"

        print("")
        print(
            "========== "
            "AI OBSERVER "
            "=========="
        )

        print(
            f"TRADE: "
            f"{symbol}"
        )

        print(
            f"OBSERVE: "
            f"{minutes} MIN"
        )

        print(
            "========================"
        )
        print("")

        for minute in range(
            minutes
        ):

            live_spot = (
                self.get_live_spot()
            )

            if live_spot:
                spot = live_spot

            print(
                f"⏱ Minute "
                f"{minute + 1}"
                f"/{minutes}"
            )

            self.save_snapshot(
                trade_id=trade_id,
                symbol=symbol,
                brain_conf=brain_conf,
                market_mode=market_mode,
                spot=spot,
                expiry=expiry
            )

            if (
                minute
                <
                minutes - 1
            ):
                time.sleep(60)

        print("")
        print(
            "✅ OBSERVATION "
            "COMPLETE"
        )

    # ==========================
    # CONTINUOUS MARKET OBSERVER
    # ==========================
    def observe_market(self, interval=60):
        import time
        from option_bot.runtime.shared_cache.cache_io import load_cache

        print("[MARKET_OBSERVER] STARTED")

        while True:
            try:
                cache = load_cache()

                spot = cache.get("spot")
                expiry = cache.get("expiry")

                if spot and expiry:
                    self.fetch_chain(
                        spot=spot,
                        expiry=expiry
                    )
                    print(
                        f"[MARKET_OBSERVER] UPDATED "
                        f"SPOT={spot}"
                    )
                else:
                    print(
                        "[MARKET_OBSERVER] "
                        "spot/expiry not ready"
                    )

            except Exception as e:
                print(
                    f"[MARKET_OBSERVER] ERROR {e}"
                )
                traceback.print_exc()

            time.sleep(interval)


if __name__ == "__main__":

    observer = (
        OptionChainObserver()
    )

    observer.observe_trade(
        trade_id="TEST_001",
        symbol=(
            "NIFTY2651923800PE"
        ),
        brain_conf=70,
        market_mode="TRENDING",
        minutes=2
    )
