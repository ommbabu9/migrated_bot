import os
from kiteconnect import KiteConnect
from urllib.parse import urlparse, parse_qs

API_KEY = "fsu2hv6pacf3twyq"
API_SECRET = "5aaai4ohcn3cvsksf4pd0hut9577ml89"
TOKEN_FILE = "/home/ubuntu/files/secrets/access_token.txt"

kite = KiteConnect(api_key=API_KEY)

print("\n👉 1) Browser me login karo:")
print(kite.login_url())

request_token = input("\n👉 2) FULL URL ya sirf request_token paste karo:\n").strip()

# extract request_token if full URL
if request_token.startswith("http"):
    parsed = urlparse(request_token)
    request_token = parse_qs(parsed.query).get("request_token", [None])[0]

if not request_token:
    raise Exception("❌ request_token extract nahi hua")

# generate session
data = kite.generate_session(request_token, api_secret=API_SECRET)
access_token = data.get("access_token")

if not access_token:
    raise Exception("❌ access_token generate nahi hua")

kite.set_access_token(access_token)

# ensure folder exists
os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)

# write token
with open(TOKEN_FILE, "w") as f:
    f.write(access_token)

print("\n✅ ACCESS TOKEN GENERATED & SAVED")
print("📁", TOKEN_FILE)
print("🔑 TOKEN =", access_token)
