import sys
sys.path.append("/home/ubuntu")

from option_bot.token_manager import get_kite

kite = get_kite()

class RealPnL:
    def total(self):
        pnl = 0
        positions = kite.positions()["net"]
        for p in positions:
            if p["product"] == "MIS" and p["quantity"] != 0:
                pnl += p["pnl"]
        return pnl
