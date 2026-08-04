import math

def nearest_strike(price, step=50):
    return int(round(price / step) * step)

def build_straddle(expiry, spot):
    strike = nearest_strike(spot)
    ce = f"NIFTY{expiry}{strike}CE"
    pe = f"NIFTY{expiry}{strike}PE"
    return ce, pe
