import requests
import sys

url = "http://127.0.0.1:8000/api/audit"
data = {
    "player_name": "LeBron James",
    "recent_points": 21,
    "market_line": 24.5,
    "file_path": "iron_curtain/data/sample_lebron.csv"
}

try:
    print(f"Testing API at {url}...")
    response = requests.post(url, data=data)
    
    if response.status_code == 200:
        print("SUCCESS: API returned 200 OK")
        print(f"Response: {response.json()}")
    else:
        print(f"FAILURE: API returned {response.status_code}")
        print(f"Detail: {response.text}")
        sys.exit(1)
        
except Exception as e:
    print(f"Error connecting to API: {e}")
    sys.exit(1)
