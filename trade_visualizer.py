import json
import matplotlib.pyplot as plt
from datetime import datetime

# ---------- FILE PATH ----------
FLOW_LOG = "option_bot/logs/paper_live.log"
TRADE_LOG = "option_bot/logs/trade_log.jsonl"


# ---------- LOAD FLOW ----------
def load_flow():
    times = []
    flows = []

    today = datetime.now().strftime("%Y-%m-%d")  # 🔥 FIX

    with open(FLOW_LOG, "r") as f:
        for line in f:
            if "[FLOW]" in line:
                try:
                    time_str = line.split("]")[0].strip("[")
                    value = float(line.split("[FLOW]")[1].strip())

                    # 🔥 FIX: add date
                    t = datetime.strptime(today + " " + time_str, "%Y-%m-%d %H:%M:%S")

                    times.append(t)
                    flows.append(value)
                except:
                    pass

    return times, flows


# ---------- LOAD TRADES ----------
def load_trades():
    entries = []
    exits = []

    with open(TRADE_LOG, "r") as f:
        for line in f:
            try:
                j = json.loads(line)
            except:
                continue

            # ENTRY
            if j.get("stage") == "OPEN":
                if "time" not in j:
                    continue

                try:
                    t = datetime.strptime(j["time"], "%Y-%m-%d %H:%M:%S")
                except:
                    continue

                price = j.get("entry_price") or j.get("premium") or 0

                entries.append({
                    "time": t,
                    "price": price
                })

            # EXIT
            if j.get("stage") == "CLOSE":
                if "time" not in j:
                    continue

                try:
                    t = datetime.strptime(j["time"], "%Y-%m-%d %H:%M:%S")
                except:
                    continue

                price = j.get("exit_price", 0)

                exits.append({
                    "time": t,
                    "price": price
                })

    return entries, exits


# ---------- PLOT ----------
def plot():
    flow_times, flows = load_flow()
    entries, exits = load_trades()

    print(f"Loaded FLOW points: {len(flows)}")
    print(f"Entries: {len(entries)} | Exits: {len(exits)}")

    plt.figure(figsize=(14, 6))

    # FLOW LINE
    plt.plot(flow_times, flows, linewidth=1)

    # ENTRY POINTS
    for e in entries:
        plt.scatter(e["time"], 0, marker="^")
        plt.text(e["time"], 0, "E", fontsize=8)

    # EXIT POINTS
    for x in exits:
        plt.scatter(x["time"], 0, marker="v")
        plt.text(x["time"], 0, "X", fontsize=8)

    plt.title("Trade vs Flow Analysis")
    plt.xlabel("Time")
    plt.ylabel("Flow")
    plt.grid()

    # 🔥 SAVE IMAGE
    plt.savefig("trade_graph.png")
    print("✅ Graph saved as trade_graph.png")


if __name__ == "__main__":
    plot()
