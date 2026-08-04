from kiteconnect import KiteConnect
import os

API_KEY = "fsu2hv6pacf3twyq"

# ✅ CORRECT PATH (Ubuntu server)
TOKEN_FILE = "/home/ubuntu/files/secrets/access_token.txt"

def load_token():
    if not os.path.exists(TOKEN_FILE):
        return None
    with open(TOKEN_FILE, "r") as f:
        return f.read().strip()

def check_token():
    token = load_token()
    if not token:
        print("❌ Token file nahi mili")
        return False

    kite = KiteConnect(api_key=API_KEY)
    kite.set_access_token(token)

    try:
        profile = kite.profile()
        print("✅ Token VALID hai")
        print("User:", profile["user_name"])
        return True
    except Exception as e:
        print("❌ Token INVALID / EXPIRED")
        print("Reason:", e)
        return False

if __name__ == "__main__":
    check_token()
