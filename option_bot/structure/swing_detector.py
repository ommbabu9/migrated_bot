from option_bot.structure.structure_config import (
    PIVOT_LEFT,
    PIVOT_RIGHT,
    MAX_HISTORY,
)


class SwingDetector:

    def __init__(self):
        self.candles = []
        self.last_pivot_time = None

    def update(self, candle):

        self.candles.append(candle)

        print(
            f"[SWING_DEBUG] "
            f"N={len(self.candles)} "
            f"T={candle.get('time')} "
            f"H={candle.get('high')} "
            f"L={candle.get('low')}"
        )

        if len(self.candles) > MAX_HISTORY:
            self.candles.pop(0)

        required = PIVOT_LEFT + PIVOT_RIGHT + 1

        if len(self.candles) < required:
            print(f"[SWING_DEBUG] candles={len(self.candles)} required={required} (waiting)")
            return {
                "ready": False,
                "confirmed": False,
                "swing_high": None,
                "swing_low": None,
            }

        center = len(self.candles) - PIVOT_RIGHT - 1
        pivot = self.candles[center]

        left = self.candles[
            center - PIVOT_LEFT: center
        ]

        right = self.candles[
            center + 1:
            center + PIVOT_RIGHT + 1
        ]

        swing_high = (
            all(pivot["high"] > c["high"] for c in left)
            and
            all(pivot["high"] > c["high"] for c in right)
        )

        swing_low = (
            all(pivot["low"] < c["low"] for c in left)
            and
            all(pivot["low"] < c["low"] for c in right)
        )

        # ========= NEW DEBUG =========
        print(
            "[SWING_COMPARE] "
            f"PIVOT_H={pivot['high']} "
            f"LEFT_H={[c['high'] for c in left]} "
            f"RIGHT_H={[c['high'] for c in right]} "
            f"HIGH={swing_high} | "
            f"PIVOT_L={pivot['low']} "
            f"LEFT_L={[c['low'] for c in left]} "
            f"RIGHT_L={[c['low'] for c in right]} "
            f"LOW={swing_low}"
        )
        # =============================

        # ==========================================================
        # DUPLICATE FILTER (FIXED)
        # Don't reject pivots when time is missing (None)
        # ==========================================================
        pivot_time = pivot.get("time")

        if (
            (swing_high or swing_low)
            and pivot_time is not None
            and pivot_time == self.last_pivot_time
        ):
            swing_high = False
            swing_low = False

        if swing_high or swing_low:
            self.last_pivot_time = pivot_time

        if swing_high:
            print(f"[PIVOT] HIGH {pivot['high']} @ {pivot_time}")

        if swing_low:
            print(f"[PIVOT] LOW {pivot['low']} @ {pivot_time}")

        print(
            f"[SWING_DEBUG] candles={len(self.candles)} "
            f"high={swing_high} "
            f"low={swing_low} "
            f"pivot_time={pivot_time}"
        )

        return {
            "ready": True,
            "confirmed": swing_high or swing_low,
            "swing_high": pivot if swing_high else None,
            "swing_low": pivot if swing_low else None,
        }
