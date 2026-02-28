import requests, base64

client_id = "beb3be8d51764da6a413383a10b5b3d6"
client_secret = "dAixEvYMHbWa2gsWoKGUWkYt0ZKKi4AwXAZYxIlJTpQq6hbzy3qdcW3q2khH2B6D"
code = "<FUc15lJHynVSA5TSlILdJpcnCUiR0tiD>"
redirect_uri = "http://localhost"

auth = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()

headers = {
    "Authorization": f"Basic {auth}",
    "Content-Type": "application/x-www-form-urlencoded"
}

data = {
    "grant_type": "authorization_code",
    "code": code,
    "redirect_uri": redirect_uri
}

resp = requests.post("https://allegro.pl/auth/oauth/token", headers=headers, data=data)
resp.raise_for_status()
tokens = resp.json()
print(tokens)