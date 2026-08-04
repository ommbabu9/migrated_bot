import csv


class TradeAnalyzer:

    def __init__(self):

        self.trades = []

    # =====================================
    # LOAD CSV
    # =====================================
    def load_trades(self):

        try:

            with open(
                "option_bot/logs/trades.csv",
                "r"
            ) as f:

                reader = csv.DictReader(f)

                for row in reader:

                    self.trades.append(row)

        except Exception as e:

            print(f"❌ LOAD ERROR : {e}")

    # =====================================
    # ANALYZE
    # =====================================
    def analyze(self):

        print("\n========== AI TRADE ANALYSIS ==========\n")

        if not self.trades:

            print("❌ NO TRADES FOUND")
            return

        for i, trade in enumerate(self.trades, start=1):

            try:

                symbol = trade.get("symbol")
                side = trade.get("side")
                pnl = float(trade.get("pnl", 0))
                reason = trade.get("reason")

                print(f"\nTRADE #{i}")

                print(f"SYMBOL : {symbol}")
                print(f"SIDE : {side}")
                print(f"PNL : {pnl}")
                print(f"EXIT : {reason}")

                # ---------------------------------
                # AI JUDGEMENT
                # ---------------------------------

                if pnl > 5:

                    verdict = "✅ STRONG TRADE"

                elif pnl > 0:

                    verdict = "🟢 SMALL WIN"

                elif pnl <= -5:

                    verdict = "❌ HARD SL / SHAKEOUT"

                else:

                    verdict = "⚠️ WEAK TRADE"

                print(f"AI VERDICT : {verdict}")

            except Exception as e:

                print(f"❌ ANALYSIS ERROR : {e}")

        print("\n=======================================\n")


if __name__ == "__main__":

    ai = TradeAnalyzer()

    ai.load_trades()

    ai.analyze()

