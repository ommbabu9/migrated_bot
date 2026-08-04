from streamlit_lightweight_charts import renderLightweightCharts
import streamlit as st
import pandas as pd
import time
import os
import json
import re
from datetime import datetime

TODAY = datetime.now().strftime("%Y-%m-%d")
CSV = f"option_bot/logs/combined_{TODAY}.csv"

# If today's CSV does not exist (weekend/holiday/market closed),
# use the latest available combined CSV for chart display only.
if not os.path.exists(CSV):
    import glob
    combined_files = sorted(glob.glob("option_bot/logs/combined_????-??-??.csv"))
    if combined_files:
        CSV = combined_files[-1]

TRADES = "option_bot/logs/trade_log.jsonl"
POSITION_FILE = "option_bot/data/position.json"

st.set_page_config(
    layout="wide",
    page_title="BOT X-RAY DASHBOARD PRO"
)

st.title("🚀 BOT X-RAY DASHBOARD PRO")
st.markdown("### 📊 TradingView Style Live Dashboard")
st.markdown("---")

# =====================================
# LOAD CSV
# =====================================

if not os.path.exists(CSV):

    st.error("❌ CSV NOT FOUND")
    st.stop()

df = pd.read_csv(CSV, names=["time","open","high","low","close","flow"])

if df.empty:

    st.warning("⚠️ EMPTY CSV")
    st.stop()

required = [
    "time",
    "open",
    "high",
    "low",
    "close"
]

for col in required:

    if col not in df.columns:

        st.error(f"❌ Missing {col}")
        st.stop()

# =====================================
# CLEAN DATA
# =====================================

df = df.dropna(subset=required)

# Use the actual date encoded in the selected CSV filename.
m_csv_date = re.search(r"combined_(\d{4}-\d{2}-\d{2})\.csv$", CSV)
data_date = m_csv_date.group(1) if m_csv_date else TODAY

df["time"] = pd.to_datetime(
    data_date + " " + df["time"].astype(str),
    errors="coerce"
)

if data_date != TODAY:
    st.info(f"📁 Showing latest available market data: {data_date}")

df = df.sort_values("time")



df = df.tail(500)

# Remove corrupted candles
# NIFTY price is normally far above 1000, so validate OHLC as positive prices.
df = df[
    (df["open"] > 0)
    &
    (df["high"] > 0)
    &
    (df["low"] > 0)
    &
    (df["close"] > 0)
]


# Market hours only (09:15 to 15:30)
df = df[
    (
        (df["time"].dt.hour > 9)
        |
        (
            (df["time"].dt.hour == 9)
            &
            (df["time"].dt.minute >= 15)
        )
    )
    &
    (
        (df["time"].dt.hour < 15)
        |
        (
            (df["time"].dt.hour == 15)
            &
            (df["time"].dt.minute <= 30)
        )
    )
]

# =====================================
# TIMEFRAME
# =====================================

timeframe = st.selectbox(

    "⏱ Timeframe",

    [
        "1min",
        "5min",
        "15min"
    ]
)

df.set_index("time", inplace=True)

if timeframe == "1min":

    tf_df = df.copy()

elif timeframe == "5min":

    tf_df = df.resample("5min").agg({

        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last"

    }).dropna()

else:

    tf_df = df.resample("15min").agg({

        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last"

    }).dropna()

tf_df = tf_df.reset_index()

# =====================================
# CHART DATA
# =====================================

candles = []

for _, row in tf_df.iterrows():

    try:

        candles.append({

            "time": int(
                row["time"].timestamp()
            ),

            "open": round(
                float(row["open"]), 2
            ),

            "high": round(
                float(row["high"]), 2
            ),

            "low": round(
                float(row["low"]), 2
            ),

            "close": round(
                float(row["close"]), 2
            )

        })

    except:
        pass

# =====================================
# CHART OPTIONS
# =====================================

chartOptions = {

    "layout": {

        "background": {

            "type": "solid",

            "color": "#0b1220"

        },

        "textColor": "#d1d4dc"

    },

    "grid": {

        "vertLines": {

            "color": "#1f2937"

        },

        "horzLines": {

            "color": "#1f2937"

        }

    },

    "crosshair": {

        "mode": 1

    },

    "rightPriceScale": {

        "borderColor": "#485c7b",

        "autoScale": True

    },

    "timeScale": {

        "borderColor": "#485c7b",

        "timeVisible": True,

        "secondsVisible": False

    }

}

flow_data = []

for _, row in tf_df.iterrows():

    try:

        flow_data.append({

            "time": int(row["time"].timestamp()),
            "value": round(float(row["flow"]),2)

        })

    except:
        pass


seriesCandlestickChart = [

{
    "type": "candlestick",

    "data": candles,

    "options": {

        "upColor": "#26a69a",

        "downColor": "#ef5350",

        "borderVisible": False,

        "wickUpColor": "#26a69a",

        "wickDownColor": "#ef5350"

    }
},

{
    "type": "line",

    "data": flow_data,

    "options": {

        "lineWidth": 2,
        "priceScaleId": "left",
        "lastValueVisible": True

    }
}

]

# =====================================
# LOAD TRADES
# =====================================

def load_trades():

    data = []

    if os.path.exists(TRADES):

        with open(TRADES) as f:

            for line in f:

                try:

                    data.append(json.loads(line))

                except:
                    pass

    return data

trades = load_trades()

today_trades = [
    t for t in trades
    if t.get("stage") == "CLOSE"
    and str(t.get("time","")).startswith(datetime.now().strftime("%Y-%m-%d"))
]

total_pnl = sum(
    t.get("pnl_points",0)
    for t in today_trades
)

wins = len([
    t for t in today_trades
    if t.get("pnl_points",0) > 0
])

loss = len([
    t for t in today_trades
    if t.get("pnl_points",0) <= 0
])

# =====================================
# LOAD POSITION
# =====================================

def load_position():

    if not os.path.exists(POSITION_FILE):

        return None

    try:

        with open(POSITION_FILE) as f:

            return json.load(f)

    except:

        return None

position = load_position()

# =====================================
# LIVE MARKET INTELLIGENCE FROM BOT LOG
# =====================================

BOT_LOG = "option_bot/logs/bot.out"

def load_live_intelligence():

    data = {
        "direction": "NONE",
        "mode": "UNKNOWN",
        "confidence": 0,
        "flow": 0,
        "trend": "UNKNOWN",
        "zone": "UNKNOWN",
        "structure_trend": "UNKNOWN",
        "active_trend": "UNKNOWN",
        "pcr": None,
        "pcr_trend": "UNKNOWN",
        "oc_score": 0,
        "market_bias": "UNKNOWN",
        "bias_score": 0,
        "dominant_side": "UNKNOWN",
    }

    if not os.path.exists(BOT_LOG):
        return data

    try:
        with open(BOT_LOG, "r", errors="ignore") as f:
            lines = f.readlines()[-3000:]
    except:
        return data

    for line in reversed(lines):

        if "[STRUCTURE] TREND=" in line and data["structure_trend"] == "UNKNOWN":
            m = re.search(r"TREND=(\S+)\s+ACTIVE=(\S+)", line)
            if m:
                data["structure_trend"] = m.group(1)
                data["active_trend"] = m.group(2)

        if "[FORENSIC_ENTRY]" in line and data["direction"] == "NONE":
            m = re.search(
                r"DIR=(\S+)\s+\|\s+CONF=(\S+)\s+\|\s+FLOW=(\S+)\s+\|\s+AVG=(\S+)\s+\|\s+MODE=(\S+)\s+\|\s+TREND=(\S+)\s+\|\s+ZONE=(\S+)\s+\|\s+OC=(\S+)",
                line
            )
            if m:
                data["direction"] = m.group(1)
                data["confidence"] = m.group(2)
                data["flow"] = m.group(3)
                data["mode"] = m.group(5)
                data["trend"] = m.group(6)
                data["zone"] = m.group(7)
                data["oc_score"] = m.group(8)

        if "[MARKET_CONTEXT]" in line and data["market_bias"] == "UNKNOWN":
            m = re.search(
                r"DIR=(\S+)\s+\|\s+MODE=(\S+)\s+\|\s+CONF=(\S+)\s+\|\s+PCR=(\S+)\s+\|\s+BIAS=(\S+)\s+\|\s+BIAS_SCORE=(\S+)\s+\|\s+DOM=(\S+)\s+\|\s+OC=(\S+)",
                line
            )
            if m:
                data["pcr"] = m.group(4)
                data["market_bias"] = m.group(5)
                data["bias_score"] = m.group(6)
                data["dominant_side"] = m.group(7)

        if "[OPTION_MEMORY]" in line and data["pcr_trend"] == "UNKNOWN":
            m = re.search(
                r"PCR_TREND=.*?'trend': '([^']+)'",
                line
            )
            if m:
                data["pcr_trend"] = m.group(1)

        if (
            data["structure_trend"] != "UNKNOWN"
            and data["direction"] != "NONE"
            and data["market_bias"] != "UNKNOWN"
            and data["pcr_trend"] != "UNKNOWN"
        ):
            break

    return data


live_intel = load_live_intelligence()

# =====================================
# LAYOUT
# =====================================

col1, col2 = st.columns([4, 1])

# =====================================
# CHART
# =====================================

with col1:

    st.write("Candles:", len(candles), "Flow:", len(flow_data))

    st.subheader("📈 Price Chart")

    chart_df = tf_df.copy()

    chart_df = chart_df.set_index("time")

    st.line_chart(chart_df["close"])

    st.subheader("🔥 Pressure / Flow")

    st.line_chart(chart_df["flow"])

# =====================================
# RIGHT PANEL
# =====================================

with col2:

    st.subheader("🧠 MARKET INTELLIGENCE")

    # Market hours: Mon-Fri, 09:15-15:30
    now = datetime.now()
    market_open = (
        now.weekday() < 5
        and (
            (now.hour > 9 or (now.hour == 9 and now.minute >= 15))
            and (now.hour < 15 or (now.hour == 15 and now.minute <= 30))
        )
    )

    if not market_open:
        st.info("⏸ MARKET CLOSED — WAITING FOR FRESH MARKET DATA")
    else:
        st.success("🟢 MARKET OPEN — LIVE INTELLIGENCE")

    d1, d2 = st.columns(2)

    with d1:
        st.metric("🎯 Direction", live_intel["direction"])
        st.metric("📊 Mode", live_intel["mode"])
        st.metric("💪 Confidence", live_intel["confidence"])
        st.metric("🔥 Flow", live_intel["flow"])
        st.metric("📐 Zone", live_intel["zone"])

    with d2:
        st.metric("📈 Structure", live_intel["structure_trend"])
        st.metric("🧭 Active Trend", live_intel["active_trend"])
        st.metric("🧠 PCR", live_intel["pcr"] if live_intel["pcr"] is not None else "N/A")
        st.metric("🔄 PCR Trend", live_intel["pcr_trend"])
        st.metric("⚡ OC Score", live_intel["oc_score"])

    st.caption(
        f'Market Bias: {live_intel["market_bias"]} | '
        f'Bias Score: {live_intel["bias_score"]} | '
        f'Dominant Side: {live_intel["dominant_side"]}'
    )

    st.markdown("---")

    # =====================================
    # TRADE CAPTURE RACE
    # Dashboard display only - no trade logic change
    # =====================================
    st.subheader("🔥 TRADE CAPTURE RACE")

    try:
        race_direction = str(live_intel.get("direction", "NONE"))
        race_mode = str(live_intel.get("mode", "UNKNOWN"))
        race_structure = str(live_intel.get("structure_trend", "UNKNOWN"))
        race_active = str(live_intel.get("active_trend", "UNKNOWN"))
        race_zone = str(live_intel.get("zone", "UNKNOWN"))

        try:
            race_conf = float(live_intel.get("confidence", 0))
        except:
            race_conf = 0.0

        try:
            race_flow = float(live_intel.get("flow", 0))
        except:
            race_flow = 0.0

        try:
            race_oc = float(live_intel.get("oc_score", 0))
        except:
            race_oc = 0.0

        # NIFTY structure is primary
        if race_structure == "UP":
            structure_score = 30
        elif race_structure == "DOWN":
            structure_score = -30
        else:
            structure_score = 0

        # Active trend support
        if race_active == "UP":
            active_score = 15
        elif race_active == "DOWN":
            active_score = -15
        else:
            active_score = 0

        # Live flow pressure
        flow_score = max(-25, min(25, race_flow * 2))

        # Option chain confirmation - secondary
        oc_component = max(-15, min(15, race_oc / 4))

        race_score = (
            structure_score
            + active_score
            + flow_score
            + oc_component
        )

        if race_score >= 55:
            race_status = "🔥🔥 CE VERY STRONG"
        elif race_score >= 30:
            race_status = "🔥 CE LEADING"
        elif race_score >= 12:
            race_status = "🟢 CE BUILDING"
        elif race_score <= -55:
            race_status = "🔥🔥 PE VERY STRONG"
        elif race_score <= -30:
            race_status = "🔥 PE LEADING"
        elif race_score <= -12:
            race_status = "🔴 PE BUILDING"
        else:
            race_status = "⚖️ NO CLEAR WINNER"

        if race_conf >= 90 and race_mode in ("TRENDING", "EXPLOSIVE"):
            capture_state = "🚀 CAPTURE ZONE"
        elif race_conf >= 70:
            capture_state = "👀 WATCHING"
        else:
            capture_state = "⏳ WAIT"

        st.markdown(
            f"""
            <div style="
                border:1px solid rgba(255,255,255,0.18);
                border-radius:14px;
                padding:14px;
                margin-bottom:10px;
                background:rgba(255,255,255,0.03);
            ">
                <div style="font-size:22px;font-weight:800;">
                    {race_status}
                </div>
                <div style="font-size:16px;margin-top:7px;">
                    {capture_state}
                </div>
                <div style="margin-top:10px;font-size:13px;line-height:1.7;">
                    🧭 Structure: <b>{race_structure}</b><br>
                    📈 Active: <b>{race_active}</b><br>
                    🔥 Flow: <b>{race_flow:.2f}</b><br>
                    ⚡ OC: <b>{race_oc:.0f}</b><br>
                    💪 Confidence: <b>{race_conf:.0f}</b><br>
                    📊 Mode: <b>{race_mode}</b><br>
                    📐 Zone: <b>{race_zone}</b>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Visual CE vs PE race bars
        ce_power = max(0, min(100, 50 + race_score))
        pe_power = max(0, min(100, 50 - race_score))

        st.caption(f"CE POWER  {ce_power:.0f}%")
        st.progress(int(ce_power))

        st.caption(f"PE POWER  {pe_power:.0f}%")
        st.progress(int(pe_power))

        st.caption(
            f"Race Score: {race_score:+.1f} | "
            f"Signal: {race_direction}"
        )

    except Exception as e:
        st.warning(f"Trade Capture Race unavailable: {e}")

    st.markdown("---")

    st.subheader("📊 BOT STATUS")

    latest_price = (

        candles[-1]["close"]

        if candles else 0
    )

    st.metric(
        "📈 LTP",
        latest_price
    )

    st.metric(
        "💰 Total PNL",
        round(total_pnl, 2)
    )

    st.metric(
        "✅ Wins",
        wins
    )

    st.metric(
        "❌ Loss",
        loss
    )

    st.markdown("---")

    st.subheader("🔥 LIVE POSITION")

    if position:

        st.json(position)

    else:

        st.info("No Active Position")

    st.markdown("---")

    st.subheader("📜 Recent Trades")

    if trades:

        for t in trades[-5:][::-1]:

            st.caption(t.get("time",""))

            st.write(
                f'{t.get("stage","")} | '
                f'{t.get("symbol","")} | '
                f'PNL={round(t.get("pnl_points",0),2)}'
            )

    else:

        st.info("No trades yet")

    st.markdown("---")
    st.subheader("🧬 Decision Timeline")

    decision_events = []

    if os.path.exists(BOT_LOG):
        try:
            with open(BOT_LOG, "r", errors="ignore") as f:
                timeline_lines = list(f)

            for line in timeline_lines:
                line = line.strip()

                if re.search(r"\[DOCTOR\].*SIGNAL=(CE|PE)", line):
                    decision_events.append(("🩺 DOCTOR", line))

                elif "[FORENSIC] GATE_CHECK" in line:
                    decision_events.append(("🚪 GATE", line))

                elif "[FORENSIC_ENTRY]" in line:
                    decision_events.append(("🔎 FORENSIC", line))

                elif "[OPTION_CHAIN]" in line and "BLOCK" in line:
                    decision_events.append(("⛔ BLOCK", line))

            for event_type, event_line in decision_events[-12:][::-1]:

                time_match = re.search(r"\[(\d{2}:\d{2}:\d{2})\]", event_line)
                event_time = time_match.group(1) if time_match else "--:--:--"

                clean_line = re.sub(r"^\[\d{2}:\d{2}:\d{2}\]\s*", "", event_line)

                if event_type == "🩺 DOCTOR":
                    clean_line = clean_line.replace("[DOCTOR] ", "")

                elif event_type == "🚪 GATE":
                    clean_line = clean_line.replace("[FORENSIC] GATE_CHECK ", "")

                elif event_type == "🔎 FORENSIC":
                    clean_line = clean_line.replace("[FORENSIC_ENTRY] ", "")

                elif event_type == "⛔ BLOCK":
                    clean_line = clean_line.replace("[OPTION_CHAIN] ", "")

                st.markdown(f"**{event_type} · {event_time}**")
                st.caption(clean_line)

        except Exception as e:
            st.warning(f"Timeline unavailable: {e}")

    if not decision_events:
        st.info("No recent decision events")


# =====================================
# AUTO REFRESH
# =====================================

time.sleep(3)

st.rerun()
