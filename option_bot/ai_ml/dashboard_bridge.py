import json
from pathlib import Path
from datetime import datetime

DASHBOARD_FILE = "option_bot/logs/ai_dashboard.json"

# ============================
# BASIC AI STATE
# ============================

state = {

    "time": str(datetime.now()),

    "ai_status": "OBSERVATION MODE",

    "ai_permission": "BLOCKED",

    "ai_thoughts": [

        "AI अभी market behavior observe कर रहा है।",

        "Execution control अभी केवल BOT के पास है।",

        "AI dashboard layer पर analysis share करेगा।"

    ],

    "warnings": [

        "Strategy auto-change disabled",

        "Minimum 200 trades required"

    ],

    "market_comment": "AI waiting for more statistical memory."

}

# ============================
# SAVE DASHBOARD MEMORY
# ============================

Path("option_bot/logs").mkdir(
    parents=True,
    exist_ok=True
)

with open(DASHBOARD_FILE, "w") as f:

    json.dump(
        state,
        f,
        indent=4,
        ensure_ascii=False
    )

print("\n========== AI DASHBOARD BRIDGE ==========\n")

print(f"Dashboard File : {DASHBOARD_FILE}")

print("\nAI Thoughts:\n")

for thought in state["ai_thoughts"]:

    print(f"• {thought}")

print("\nWarnings:\n")

for w in state["warnings"]:

    print(f"⚠️ {w}")

print("\n=========================================\n")
