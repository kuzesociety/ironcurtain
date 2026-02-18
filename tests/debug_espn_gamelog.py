import requests
import pandas as pd

def debug_gamelog():
    # ID for LaMelo Ball (CHA) or someone active
    # Let's verify roster first to get a valid ID
    print("Fetching Roster for CHA (30)...")
    r = requests.get("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/30/roster")
    data = r.json()
    athletes = data.get('athletes', [])
    if not athletes:
        print("No athletes found for CHA.")
        return

    player = athletes[0]
    pid = player['id']
    name = player['fullName']
    print(f"Testing Gamelog for {name} ({pid})...")

    # Try fetching last 3 seasons
    seasons = [2024, 2025, 2026]
    for yr in seasons:
        print(f"\n--- Testing Season {yr} ---")
        url = f"https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba/athletes/{pid}/gamelog?season={yr}"
        try:
            r = requests.get(url, timeout=5)
            data = r.json()
            # Count events
            count = 0
            if 'seasonTypes' in data:
                for st in data['seasonTypes']:
                    for cat in st.get('categories', []):
                         count += len(cat.get('events', []))
            print(f"Season {yr}: Found {count} games.")
        except Exception as e:
            print(f"Season {yr} Failed: {e}")

if __name__ == "__main__":
    debug_gamelog()
