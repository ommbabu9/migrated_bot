# option_bot/utils/footprint_logger.py
# FULL MARKET FOOTPRINT LOGGER (Research Version)
# Saves candle + engine decisions + trade details
# Jai Jagannath 🙏

import csv
import os
from datetime import datetime


# ---------- GOOGLE DRIVE CSV ----------
FILE = "/home/ubuntu/gdrive/bot_logs/market_footprint.csv"


# ---------- ENSURE DIRECTORY ----------
def _ensure_folder():

    folder = os.path.dirname(FILE)

    if not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)


# ---------- CREATE HEADER ----------
def _create_header():

    with open(FILE, "w", newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            "time",
            "open",
            "high",
            "low",
            "close",
            "engine",
            "signal",
            "trade",
            "symbol",
            "premium",
            "reason"
        ])


# ---------- FORMAT TIME ----------
def _format_time(t):

    if isinstance(t, datetime):
        return t.strftime("%Y-%m-%d %H:%M:%S")

    return str(t)


# ---------- MAIN LOGGER ----------
def log_footprint(
    candle,
    engine="",
    signal="",
    trade="",
    symbol="",
    premium="",
    reason=""
):

    try:

        # Ensure folder exists
        _ensure_folder()

        # Create header if file missing
        if not os.path.exists(FILE):
            _create_header()

        # Prepare row
        row = [
            _format_time(candle.get("time")),
            candle.get("open"),
            candle.get("high"),
            candle.get("low"),
            candle.get("close"),
            engine,
            signal,
            trade,
            symbol,
            premium,
            reason
        ]

        # Write row
        with open(FILE, "a", newline="") as f:

            writer = csv.writer(f)

            writer.writerow(row)

            f.flush()

    except Exception as e:

        # Never crash bot
        print("[FOOTPRINT LOGGER ERROR]", e)
