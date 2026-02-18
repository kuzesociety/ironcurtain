
import requests
import json

def check_for_props():
    # Use a known game ID from previous debugs (e.g., HOU @ CHA from earlier)
    # We need a valid active or upcoming game ID.
    # Let's fetch the scoreboard first to get a valid ID.
    
    scoreboard_url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
    try:
        r = requests.get(scoreboard_url)
        data = r.json()
        events = data.get('events', [])
        if not events:
            print("No games found today. Cannot debug props.")
            return

        game_id = events[0]['id']
        print(f"Checking Game ID: {game_id} ({events[0]['name']})")
        
        # 1. Check Summary Endpoint
        summary_url = f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={game_id}"
        print(f"Fetching Summary: {summary_url}")
        r_sum = requests.get(summary_url)
        data_sum = r_sum.json()
        
        # Save to file for inspection if huge
        with open('debug_summary.json', 'w') as f:
            json.dump(data_sum, f, indent=2)
            
        # Recursive search for "odds" or "props" in keys
        def search_keys(obj, path=""):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if "odd" in k.lower() or "prop" in k.lower():
                        print(f"Found keyword in key: {path}.{k}")
                    search_keys(v, f"{path}.{k}")
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    search_keys(item, f"{path}[{i}]")

        print("Searching Summary for 'odds'/'prop'...")
        search_keys(data_sum)
        
        # 2. Check if there's a specific 'odds' endpoint ?
        # Not standard, but sometimes exists.
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_for_props()
