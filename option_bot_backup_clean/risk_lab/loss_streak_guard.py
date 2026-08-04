# option_bot/risk/loss_streak_guard.py

import json
import os

FILE = "option_bot/risk/loss_streak_state.json"
MAX_STREAK = 3


class LossStreakGuard:

    def __init__(self):
        self.streak = 0
        self._load()

    def _load(self):
        if os.path.exists(FILE):
            with open(FILE, "r") as f:
                data = json.load(f)
                self.streak = data.get("streak", 0)

    def _save(self):
        with open(FILE, "w") as f:
            json.dump({"streak": self.streak}, f)

    def update(self, pnl):
        if pnl < 0:
            self.streak += 1
        else:
            self.streak = 0

        self._save()

    def allows_trade(self):
        return self.streak < MAX_STREAK

    def get_streak(self):
        return self.streak
