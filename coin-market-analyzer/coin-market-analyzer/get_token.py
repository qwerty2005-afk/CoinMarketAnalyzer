import requests
import base64

CLIENT_ID = "RomanPyl-CoinMark-PRD-34e9cc410-7ac7cf32"
CLIENT_SECRET = "PRD-4e9cc410d2c6-543b-4bc1-92ee-60f2"

auth = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
headers = {
    "Authorization": f"Basic {auth}",
    "Content-Type": "application/x-www-form-urlencoded"
}
data = {
    "grant_type": "client_credentials",
    "scope": "https://api.ebay.com/oauth/api_scope"
}

r = requests.post("https://api.ebay.com/identity/v1/oauth2/token", headers=headers, data=data)
print(r.status_code)
print(r.json())
