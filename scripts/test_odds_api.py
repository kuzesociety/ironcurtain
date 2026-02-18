import requests
import json

API_KEY = "b4aa0a628008c0c918794e27caeef7fb"
SPORT = "basketball_nba"
REGIONS = "us"
MARKETS = "h2h,spreads,totals" # Basic markets
# MARKETS = "player_points" # Advanced market (usually paid)

def test_api():
    print(f"Testing API Key: {API_KEY}")
    
    # 1. Get Active Events
    url = f"https://api.the-odds-api.com/v4/sports/{SPORT}/odds/?regions={REGIONS}&markets={MARKETS}&oddsFormat=american&apiKey={API_KEY}"
    print(f"Fetching: {url}")
    
    response = requests.get(url)
    
    if response.status_code != 200:
        print(f"Error: {response.status_code}")
        print(response.text)
        return

    data = response.json()
    print(f"Success! Found {len(data)} games.")
    
    if len(data) > 0:
        game_id = data[0]['id']
        print(f"Sample Game: {data[0]['home_team']} vs {data[0]['away_team']} (ID: {game_id})")
        
        # 2. Try to fetch Player Props for this game
        # Note: This often requires a paid plan, checking response code.
        prop_url = f"https://api.the-odds-api.com/v4/sports/{SPORT}/events/{game_id}/odds?regions={REGIONS}&markets=player_points&oddsFormat=american&apiKey={API_KEY}"
        print(f"\nTesting Player Props access for game {game_id}...")
        prop_res = requests.get(prop_url)
        
        if prop_res.status_code == 200:
            print("Player Props Access: GRANTED")
            props = prop_res.json()
            print(json.dumps(props, indent=2)[:500]) # First 500 chars
        else:
            print(f"Player Props Access: DENIED or Error ({prop_res.status_code})")
            print(prop_res.text)

        # Check Usage Headers
        print("\n--- Usage ---")
        print(f"Requests Remaining: {response.headers.get('x-requests-remaining')}")
        print(f"Requests Used: {response.headers.get('x-requests-used')}")

if __name__ == "__main__":
    test_api()
