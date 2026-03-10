# quick test locally first   jsut for testing purposes 
import requests

r = requests.post(
    "https://powered-points-boats-door.trycloudflare.com/api/generate",
    json={"model": "mistral", "prompt": "say hi", "stream": False},
    headers={"Content-Type": "application/json",
             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    timeout=120
)
print(r.status_code)
print(r.text[:200])