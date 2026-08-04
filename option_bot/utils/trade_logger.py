import csv
import os
from datetime import datetime

FILE_PATH = os.path.expanduser("~/files/option_bot/logs/trades.csv")

def log_trade(data):

    file_exists = os.path.isfile(FILE_PATH)

    with open(FILE_PATH, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=data.keys())

        if not file_exists:
            writer.writeheader()

        writer.writerow(data)
