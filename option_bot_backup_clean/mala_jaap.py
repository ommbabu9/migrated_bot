# option_bot/mala_jaap.py
# MALA JAAP — DAILY AUTO BACKTEST + WAIT LOOP
# Jai Jagannath 🙏

import time
from datetime import datetime, time as dtime
import pytz
import subprocess
import os

IST = pytz.timezone("Asia/Kolkata")

DATA_SCRIPT = "fetch_nifty_1m.py"
BACKTEST_CMD = ["python3", "-m", "option_bot.backtest.run_backtest"]

LOG_FILE = "mala_jaap.log"


def log(msg):
    ts = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")


def wait_till_morning():
    while True:
        now = datetime.now(IST).time()
        if now >= dtime(9, 0):
            return
        log("⏳ Waiting for morning 9:00 IST...")
        time.sleep(60)


def run_data_fetch():
    log("📥 Fetching new NIFTY data")
    os.system("export PYTHONPATH=/home/ubuntu && python3 fetch_nifty_1m.py")


def run_backtest():
    log("🧪 Running backtest")
    subprocess.run(BACKTEST_CMD)


def mala_loop():
    mala_count = 0
    log("🧿 MALA JAAP BOT STARTED")

    while True:
        wait_till_morning()

        mala_count += 1
        log(f"🔁 STARTING MALA #{mala_count}")

        run_data_fetch()
        run_backtest()

        log(f"✅ MALA #{mala_count} COMPLETED")
        log("🌙 Sleeping till next day")

        # sleep full day
        time.sleep(60 * 60 * 24)


if __name__ == "__main__":
    mala_loop()
