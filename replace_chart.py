from pathlib import Path

p = Path("bot_dashboard.py")

txt = p.read_text()

start = txt.index('candles = []')
end = txt.index('# =====================================\n# LOAD TRADES')

new_block = '''
candles = []

for _, row in tf_df.iterrows():

    try:

        candles.append({

            "time": row["time"].strftime("%Y-%m-%dT%H:%M:%S"),

            "open": float(row["open"]),

            "high": float(row["high"]),

            "low": float(row["low"]),

            "close": float(row["close"])

        })

    except Exception as e:

        print("CANDLE ERROR:", e)

print("TOTAL CANDLES:", len(candles))

print(candles[:3])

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

    "width": 900,

    "height": 600,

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
        "borderColor": "#485c7b"
    },

    "timeScale": {

        "borderColor": "#485c7b",

        "timeVisible": True
    }
}

seriesCandlestickChart = [{

    "type": "Candlestick",

    "data": candles,

    "options": {

        "upColor": "#26a69a",

        "downColor": "#ef5350",

        "borderVisible": False,

        "wickUpColor": "#26a69a",

        "wickDownColor": "#ef5350"
    }
}]
'''

txt = txt[:start] + new_block + txt[end:]

p.write_text(txt)

print("CHART FIXED")
