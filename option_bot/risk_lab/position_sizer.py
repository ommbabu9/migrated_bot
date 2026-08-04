# 🔥 POSITION SIZER (SMART SCALING)
# Jai Jagannath 🙏

class PositionSizer:

    def __init__(self):
        self.current_lot = 1

    def get_size(self, daily_pnl):

        # 🔥 SAFE SCALING LOGIC
        if daily_pnl >= 10:
            self.current_lot = 3
        elif daily_pnl >= 5:
            self.current_lot = 2
        else:
            self.current_lot = 1

        return self.current_lot
