latest_flow = 0

latest_trend = "RANGE"

# Dedicated Dow / market-structure trend.
# Do not overwrite this with Brain ACTIVE trend.
latest_structure_trend = "RANGE"

latest_zone = "MID"

latest_market_mode = "ROTATIONAL"

latest_confidence = 0

active_symbol = None
active_direction = None


# ==========================
# LIVE OPTION CACHE
# ==========================

live_option_cache = {}
live_option_timestamp = None


# =====================================
# OPTION CHAIN RAM MEMORY
# =====================================
option_chain_memory = []

OPTION_CHAIN_MEMORY_LIMIT = 100

def remember_option_chain(snapshot):
    global option_chain_memory

    option_chain_memory.append(snapshot)

    if len(option_chain_memory) > OPTION_CHAIN_MEMORY_LIMIT:
        option_chain_memory = option_chain_memory[-OPTION_CHAIN_MEMORY_LIMIT:]


# =====================================
# OPTION CHAIN MEMORY READER
# =====================================

def get_last_snapshot():
    if not option_chain_memory:
        return None
    return option_chain_memory[-1]


def get_last_n_snapshots(n=5):
    if n <= 0:
        return []
    return option_chain_memory[-n:]


def clear_option_chain_memory():
    global option_chain_memory
    option_chain_memory.clear()


# =====================================
# OPTION CHAIN TREND
# =====================================

def get_pcr_trend():
    snaps = get_last_n_snapshots(2)

    if len(snaps) < 2:
        return None

    try:
        old = snaps[-2]["analysis"]["pcr"]
        new = snaps[-1]["analysis"]["pcr"]

        return {
            "old": old,
            "new": new,
            "delta": new - old,
            "trend": (
                "UP" if new > old
                else "DOWN" if new < old
                else "FLAT"
            )
        }

    except Exception:
        return None


# =====================================
# OPTION CHAIN OI TREND
# =====================================

def get_oi_trend():
    snaps = get_last_n_snapshots(2)

    if len(snaps) < 2:
        return None

    try:
        old = snaps[-2]["analysis"]
        new = snaps[-1]["analysis"]

        return {
            "call_oi_delta": new.get("call_oi", 0) - old.get("call_oi", 0),
            "put_oi_delta": new.get("put_oi", 0) - old.get("put_oi", 0),
            "call_writer": (
                "ADDING"
                if new.get("call_oi", 0) > old.get("call_oi", 0)
                else "EXITING"
            ),
            "put_writer": (
                "ADDING"
                if new.get("put_oi", 0) > old.get("put_oi", 0)
                else "EXITING"
            )
        }

    except Exception:
        return None


# =====================================
# MEMORY INTELLIGENCE
# =====================================
def get_memory_summary(n=10):
    snaps = get_last_n_snapshots(n)

    if not snaps:
        return None

    pcrs = [
        s["analysis"].get("pcr", 0)
        for s in snaps
        if "analysis" in s
    ]

    return {
        "samples": len(snaps),
        "latest": snaps[-1],
        "avg_pcr": sum(pcrs) / len(pcrs) if pcrs else 0,
        "max_pcr": max(pcrs) if pcrs else 0,
        "min_pcr": min(pcrs) if pcrs else 0,
        "trend": (
            "UP"
            if len(pcrs) >= 2 and pcrs[-1] > pcrs[0]
            else "DOWN"
            if len(pcrs) >= 2 and pcrs[-1] < pcrs[0]
            else "FLAT"
        )
    }


# =====================================
# OPTION CHAIN AI SCORE
# =====================================
def get_option_chain_score():
    memory = get_memory_summary(10)
    pcr = get_pcr_trend()
    oi = get_oi_trend()

    score = 0

    # ==========================
    # CURRENT PCR LEVEL
    # ==========================
    if memory:
        latest = memory.get("latest", {})
        analysis = latest.get("analysis", latest)
        latest_pcr = analysis.get("pcr", 1.0)

        if latest_pcr >= 1.30:
            score += 40
        elif latest_pcr >= 1.15:
            score += 20
        elif latest_pcr <= 0.70:
            score -= 40
        elif latest_pcr <= 0.85:
            score -= 20

    # ==========================
    # PCR TREND
    # ==========================
    if pcr:
        if pcr["delta"] > 0:
            score += 10
        elif pcr["delta"] < 0:
            score -= 10

    # ==========================
    # OI CONFIRMATION
    # ==========================
    if oi:
        if oi["put_writer"] == "ADDING":
            score += 10
        elif oi["put_writer"] == "EXITING":
            score -= 10

        if oi["call_writer"] == "EXITING":
            score += 10
        elif oi["call_writer"] == "ADDING":
            score -= 10

    score = max(-60, min(60, score))
    return int(score)

# =====================================
# CENTRAL MARKET INTELLIGENCE BOARD
# =====================================

market_intelligence = {
    "time": None,
    "spot": None,

    "flow": 0,
    "trend": "RANGE",
    "zone": "MID",
    "market_mode": "ROTATIONAL",
    "confidence": 0,
    "momentum_health": 0,

    "pcr": None,
    "call_oi": 0,
    "put_oi": 0,
    "support": None,
    "resistance": None,
    "oc_score": 0,

    "entry_bias": "NEUTRAL",
    "reason": [],

    # V2 Market Structure
    "structure": {}
}


def update_market_intelligence(**kwargs):

    global market_intelligence

    caller = inspect.stack()[1]
    print(
        f"[BOARD_CALLER] "
        f"{caller.filename}:{caller.lineno} "
        f"{caller.function}"
    )

    print("[BOARD_KWARGS]", kwargs)

    for k, v in kwargs.items():
        market_intelligence[k] = v

    print("[MARKET_BOARD]", market_intelligence)


def get_market_intelligence():

    return market_intelligence.copy()



# =====================================
# LIQUIDITY MEMORY
# =====================================
import inspect

latest_liquidity_event = None
