import json
import csv


class AIMLEngine:

    def __init__(self, log=None):

        self.log = log

        self.live_logs = []
        self.trade_logs = []
        self.trade_csv = []

    # =====================================
    # READ PAPER LIVE LOG
    # =====================================
    def read_live_log(self):

        try:

            with open("option_bot/logs/paper_live.log", "r") as f:

                lines = f.readlines()

                self.live_logs = lines[-200:]

            if self.log:
                self.log(
                    "AI",
                    f"LIVE LOG LOADED = {len(self.live_logs)}"
                )

        except Exception as e:

            if self.log:
                self.log("AI", f"LIVE LOG ERROR {e}")

    # =====================================
    # READ JSON TRADE LOG
    # =====================================
    def read_trade_json(self):

        try:

            trades = []

            with open(
                "option_bot/logs/trade_log.jsonl",
                "r"
            ) as f:

                for line in f:

                    line = line.strip()

                    if not line:
                        continue

                    trades.append(json.loads(line))

            self.trade_logs = trades

            if self.log:
                self.log(
                    "AI",
                    f"JSON TRADES LOADED = {len(self.trade_logs)}"
                )

        except Exception as e:

            if self.log:
                self.log("AI", f"JSON LOG ERROR {e}")

    # =====================================
    # READ CSV TRADE LOG
    # =====================================
    def read_trade_csv(self):

        try:

            rows = []

            with open(
                "option_bot/logs/trades.csv",
                "r"
            ) as f:

                reader = csv.DictReader(f)

                for row in reader:
                    rows.append(row)

            self.trade_csv = rows[-100:]

            if self.log:
                self.log(
                    "AI",
                    f"CSV TRADES LOADED = {len(self.trade_csv)}"
                )

        except Exception as e:

            if self.log:
                self.log("AI", f"CSV ERROR {e}")

    # =====================================
    # LOAD EVERYTHING
    # =====================================
    def load_all_data(self):

        self.read_live_log()
        self.read_trade_json()
        self.read_trade_csv()

    # =====================================
    # SIMPLE REPORT
    # =====================================
    def report(self):

        print("\n========== AI REPORT ==========\n")

        print(
            f"LIVE LOGS : {len(self.live_logs)}"
        )

        print(
            f"JSON TRADES : {len(self.trade_logs)}"
        )

        print(
            f"CSV TRADES : {len(self.trade_csv)}"
        )

        # =====================================
        # BASIC ANALYSIS
        # =====================================

        total = 0
        wins = 0
        losses = 0

        ce_count = 0
        pe_count = 0

        total_pnl = 0

        for row in self.trade_logs:
            try:
                # ONLY CLOSED EXECUTED TRADES
                if row.get("stage") != "CLOSE":
                    continue

                
                pnl = float(row.get("pnl_points", 0))

                # FILTER CORRUPTED/BAD LOGS
                exit_price = float(row.get("exit_price", 0))

                if exit_price <= 0:
                    continue

                if abs(pnl) > 80:
                    continue


                total += 1
                total_pnl += pnl

                if pnl > 0:
                    wins += 1
                elif pnl < 0:
                    losses += 1

                trade_id = row.get("trade_id")

                symbol = ""

                for t in self.trade_logs:
                    if (
                        t.get("trade_id") == trade_id
                        and t.get("stage") == "OPEN"
                    ):
                        symbol = t.get("symbol", "")
                        break

                if symbol.endswith("CE"):
                    ce_count += 1
                elif symbol.endswith("PE"):
                    pe_count += 1

            except Exception:
                pass

        print("")

        print(f"TOTAL TRADES : {total}")
        print(f"WINS : {wins}")
        print(f"LOSSES : {losses}")

        if total > 0:

            winrate = round((wins / total) * 100, 2)

            avg_pnl = round(total_pnl / total, 2)

            print(f"WINRATE : {winrate}%")
            print(f"AVG PNL : {avg_pnl}")

        print(f"CE TRADES : {ce_count}")
        print(f"PE TRADES : {pe_count}")
        # EXIT QUALITY ANALYSIS
        best_trade = None
        worst_trade = None
        big_wins = 0
        big_losses = 0

        for row in self.trade_logs:
            try:
                if row.get("stage") != "CLOSE":
                    continue

                p = float(row.get("pnl_points", 0))
                exit_price = float(row.get("exit_price", 0))

                # FILTER CORRUPTED/BAD LOGS
                if exit_price <= 0:
                    continue

                if abs(p) > 80:
                    continue

                if p >= 10:
                    big_wins += 1
                elif p <= -10:
                    big_losses += 1

                if best_trade is None or p > best_trade:
                    best_trade = p

                if worst_trade is None or p < worst_trade:
                    worst_trade = p

            except Exception:
                pass

        print(f"BIG WINS (+10+) : {big_wins}")
        print(f"BIG LOSSES (-10+) : {big_losses}")
        print(f"BEST TRADE : {round(best_trade,2) if best_trade is not None else 0}")
        print(f"WORST TRADE : {round(worst_trade,2) if worst_trade is not None else 0}")


        print("\n================================\n")


if __name__ == "__main__":

    ai = AIMLEngine()

    ai.load_all_data()

    ai.report()
