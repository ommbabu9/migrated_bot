import os
import shutil
from datetime import datetime


ARCHIVE_ROOT = "option_bot/archive"


def backup():

    today = datetime.now().strftime("%Y-%m-%d")

    backup_dir = f"{ARCHIVE_ROOT}/{today}"

    os.makedirs(backup_dir, exist_ok=True)

    files_to_backup = [

        "option_bot/logs/paper_live.log",
        "option_bot/logs/trades.csv",
        "option_bot/logs/trade_log.jsonl"

    ]

    print("\n========== AI BACKUP ==========\n")

    for file_path in files_to_backup:

        try:

            if not os.path.exists(file_path):

                print(f"❌ NOT FOUND : {file_path}")
                continue

            filename = os.path.basename(file_path)

            destination = f"{backup_dir}/{filename}"

            shutil.copy2(file_path, destination)

            print(f"✅ BACKUP : {filename}")

        except Exception as e:

            print(f"❌ ERROR : {file_path} → {e}")

    print("\n================================\n")


if __name__ == "__main__":

    backup()
