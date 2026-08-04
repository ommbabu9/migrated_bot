from option_bot.selection.option_selector import load_instruments

def build_strikes(center, depth=5):
    strikes = []
    for i in range(-depth, depth + 1):
        strikes.append(center + (i * 50))
    return strikes

def build_symbols(center, expiry):
    instruments = load_instruments()
    symbols = []

    for strike in build_strikes(center):
        for opt_type in ("CE", "PE"):
            match = next(
                (
                    i for i in instruments
                    if i["name"] == "NIFTY"
                    and i["instrument_type"] == opt_type
                    and i["expiry"] == expiry
                    and i["strike"] == float(strike)
                ),
                None,
            )
            if match:
                symbols.append("NFO:" + match["tradingsymbol"])

    return symbols
