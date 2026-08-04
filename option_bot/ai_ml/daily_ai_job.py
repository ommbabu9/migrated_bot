from option_bot.ai_ml.backup_engine import backup
from option_bot.ai_ml.cloud_backup import upload


def run():

    print("\n========== DAILY AI JOB ==========\n")

    # ---------------------------------
    # LOCAL BACKUP
    # ---------------------------------
    print("📦 LOCAL BACKUP STARTED")
    backup()

    # ---------------------------------
    # CLOUD BACKUP
    # ---------------------------------
    print("☁️ CLOUD BACKUP STARTED")
    upload()

    print("\n========== AI JOB FINISHED ==========\n")


if __name__ == "__main__":

    run()
