import requests
import json

try:
    res = requests.get("http://127.0.0.1:8000/api/games")
    print("Status:", res.status_code)
    print("Content:", res.text)
except Exception as e:
    print("Error:", e)
