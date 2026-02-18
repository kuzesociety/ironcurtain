
import requests
import json

def get_player_info(player_id):
    # Try web_url base
    base_url = "https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba"
    
    # 1. Athlete Endpoint
    url1 = f"{base_url}/athletes/{player_id}"
    print(f"Testing {url1}")
    try:
        r = requests.get(url1, timeout=5)
        if r.status_code == 200:
            data = r.json()
            # print(json.dumps(data, indent=2)[:500])
            player = data.get('athlete', {}) 
            print(f"Endpoint 1 Name: {player.get('displayName')}")
    except Exception as e:
        print(f"Endpoint 1 Error: {e}")

    # 2. Gamelog Endpoint (Does it have header?)
    url2 = f"{base_url}/athletes/{player_id}/gamelog"
    print(f"Testing {url2}")
    try:
        r = requests.get(url2, timeout=5)
        if r.status_code == 200:
            data = r.json()
            # Check for name in root or similar
            # often it's in data['team']['athletes'][0] or just data['displayName']?
            # Let's print keys
            print(f"Endpoint 2 Keys: {list(data.keys())}")
            
            # Check inside 'seasonTypes'? No...
            # Maybe it provides context?
            # Let's look for 'displayName'
            if 'displayName' in data:
                 print(f"Endpoint 2 Name (Direct): {data['displayName']}")
            
            # Sometimes it's nowhere in gamelog response structure unless we used a different include.
    except Exception as e:
        print(f"Endpoint 2 Error: {e}")

get_player_info("1966") # LeBron
