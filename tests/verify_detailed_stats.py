
import requests
import sys

def verify():
    # 1. Get Games
    try:
        r = requests.get("http://127.0.0.1:8000/api/games")
        games = r.json()
        if not games:
            print("No games found.")
            return

        g = games[0]
        print(f"Checking Game: {g['visitor']} @ {g['home']}")
        
        # Check Logos
        if 'home_logo' not in g or 'visitor_logo' not in g:
            print("FAILED: Logos missing in game object.")
            sys.exit(1)
        print(f"Logos Found: {g['home_logo'][:30]}...")

        # 2. Analyze
        url = f"http://127.0.0.1:8000/api/games/{g['game_id']}/analyze?home_id={g['home_id']}&visitor_id={g['visitor_id']}"
        print(f"Analyzing {url}...")
        r = requests.get(url)
        data = r.json()
        
        # Check Player Stats
        if not data['home_team']['players']:
            print("No players analyzed.")
            return

        p = data['home_team']['players'][0]
        print(f"Checking Player: {p['name']}")
        
        required_fields = ['stat_mode', 'stat_median', 'sample', 'recent_points']
        for field in required_fields:
            if field not in p:
                print(f"FAILED: Field '{field}' missing in player object.")
                sys.exit(1)
        
        print(f"Stats: Mode={p['stat_mode']}, Median={p['stat_median']}, Sample={p['sample']}")
        print("SUCCESS: All detailed fields present.")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    verify()
