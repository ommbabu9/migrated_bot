# option_bot/token_manager.py
# Jai Jagannath 🙏

from kiteconnect import KiteConnect
import os
import sys
import traceback

API_KEY = "fsu2hv6pacf3twyq"
TOKEN_FILE = "/home/ubuntu/files/secrets/access_token.txt"

_kite = None   # 🔒 singleton


def get_kite():
    global _kite

    # 1️⃣ Reuse existing verified connection
    if _kite is not None:
        return _kite

    # 2️⃣ Token file must exist
    if not os.path.exists(TOKEN_FILE):
        print(f"❌ ACCESS TOKEN FILE NOT FOUND: {TOKEN_FILE}")
        sys.exit(1)

    with open(TOKEN_FILE, "r") as f:
        token = f.read().strip()

    if not token:
        print("❌ ACCESS TOKEN FILE EMPTY")
        sys.exit(1)

    # 3️⃣ Create Kite connection
    kite = KiteConnect(api_key=API_KEY)
    kite.set_access_token(token)

    # 4️⃣ HARD REAL VALIDATION (THIS IS IMPORTANT)
    try:
        # profile() कभी-कभी false positive देता है
        kite.ltp("NSE:NIFTY 50")

        print("✅ Zerodha token VERIFIED (LTP OK)")
        _kite = kite
        return kite

    except Exception as e:
        print("❌ Zerodha token INVALID / EXPIRED")
        print("Reason:", e)
        traceback.print_exc()
        sys.exit(1)
