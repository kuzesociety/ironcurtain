
import requests
import json

def test_url(url, params):
    try:
        print(f"Testing {url} with {params}")
        r = requests.get(url, params=params, timeout=5)
        print(f"Status: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            print(json.dumps(data, indent=2)[:500]) # First 500 chars
            return data
        else:
            print(r.text[:200])
    except Exception as e:
        print(f"Error: {e}")

# Method 1: Common V3
url1 = "http://site.api.espn.com/apis/common/v3/search"
params1 = {
    "region": "us",
    "lang": "en",
    "q": "LeBron",
    "limit": 5,
    "type": "player",
    "sport": "basketball",
    "league": "nba"
}

test_url(url1, params1)
