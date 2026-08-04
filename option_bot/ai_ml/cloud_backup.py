import os
import subprocess
from datetime import datetime


GDRIVE_REMOTE = "gdrive:bot_logs"


def upload():

    today = datetime.now().strftime("%Y-%m-%d")

    local_dir = f"option_bot/archive/{today}"

    remote_dir = f"{GDRIVE_REMOTE}/{today}"

    print("\n========== CLOUD BACKUP ==========\n")

    if not os.path.exists(local_dir):

        print(f"❌ LOCAL ARCHIVE NOT FOUND : {local_dir}")
        return

    cmd = [

        "rclone",
        "copy",
        local_dir,
        remote_dir

    ]

    try:

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True
        )

        if result.returncode == 0:

            print("✅ GOOGLE DRIVE BACKUP SUCCESS")

        else:

            print("❌ GOOGLE DRIVE BACKUP FAILED")
            print(result.stderr)

    except Exception as e:

        print(f"❌ CLOUD ERROR : {e}")

    print("\n==================================\n")


if __name__ == "__main__":

    upload()
