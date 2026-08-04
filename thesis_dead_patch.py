from pathlib import Path
from shutil import copy2
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")

exit_file = Path("option_bot/engine/exit_logic.py")
brain_file = Path("option_bot/brain/brain_controller.py")

copy2(exit_file, exit_file.with_suffix(f".py.BACKUP_THESIS_{ts}"))
copy2(brain_file, brain_file.with_suffix(f".py.BACKUP_THESIS_{ts}"))

exit_text = exit_file.read_text()
brain_text = brain_file.read_text()

print("✅ Backup created")

# ------------------------------------------------------------------
# PATCH 1 : Fix SL confirmation mismatch (4 -> 2)
# ------------------------------------------------------------------

old = """if (
                    trade["sl_hits"] < 4
                ):
                    return None"""

new = """if (
                    trade["sl_hits"] < 2
                ):
                    return None"""

if old in exit_text:
    exit_text = exit_text.replace(old, new)
    print("✅ Patched SL confirmation 4 -> 2")
else:
    print("⚠️ SL confirmation block not found")

# ------------------------------------------------------------------
# Remaining Thesis Dead / Regime patch will be added next.
# ------------------------------------------------------------------

exit_file.write_text(exit_text)
brain_file.write_text(brain_text)

print("✅ Patch completed")
