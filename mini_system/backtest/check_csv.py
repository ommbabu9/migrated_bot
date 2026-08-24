from pathlib import Path

files = sorted(Path("option_bot/data").rglob("*.csv"))

print("CSV FILES FOUND:", len(files))
for f in files:
    print(f)
