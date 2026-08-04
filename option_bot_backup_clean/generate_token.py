# option_bot/generate_token.py
from kiteconnect import KiteConnect
import os

API_KEY = "fsu2hv6pacf3twyq"
API_SECRET = "YOUR_API_SECRET_HERE"   # 👈 Zerodha secret डालो
TOKEN_FILE = "/home/ubuntu/files/secrets/access_token.txt"

def main():
    kite = KiteConnect(api_key=API_KEY)

    print("\n👉 Login URL (browser me kholo):")
    print(kite.login_url())

    request_token = input("\n👉 request_token paste karo: ").strip()

    data = kite.generate_session(request_token, api_secret=API_SECRET)
    access_token = data["access_token"]

    os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
    with open(TOKEN_FILE, "w") as f:
        f.write(access_token)

    print("\n✅ Access token saved:", TOKEN_FILE)

if __name__ == "__main__":
    main()
