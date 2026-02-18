import requests
import json
from datetime import datetime

def debug_odds():
    # Logic from get_todays_games (lines 106-114 of espn.py)
    # date_str = datetime.now().strftime("%Y%m%d")
    # Try with dates parameter to see if ML is missing
    # HOU @ CHA is on 2026-02-19
    url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20260219"
    print(f"Fetching: {url}")
    
    res = requests.get(url)
    data = res.json()
    
    if data.get('events'):
        print(f"Found {len(data['events'])} events (Default Date)")
        event = data['events'][0]
        print(f"Game: {event['name']}")
        
        # Check Competitions -> Odds
        for comp in event['competitions']:
            if 'odds' in comp:
                print("--- ODDS FOUND ---")
                print(json.dumps(comp['odds'], indent=2))
            else:
                print("No odds in competition.")
                
            # usage in get_todays_games:
            # game['odds'] = comp.get('odds', [{}])[0].get('details', 'N/A')
            # It only grabs 'details' (the Spread).
            # User wants Moneyline + Open.
            
    else:
        print("No events found (Default Date).")
    print(f"\nGame: {event['name']}")
    
    # Check 'competitions' -> 'odds'
    competition = event['competitions'][0]
    if 'odds' in competition:
        print("\n--- Odds Data ---")
        print(json.dumps(competition['odds'], indent=2))
    else:
        print("\nNo 'odds' field in competition.")

    # Check links for other endpoints?
    # sometimes odds are in a separate 'pickcenter' endpoint

if __name__ == "__main__":
    debug_odds()
