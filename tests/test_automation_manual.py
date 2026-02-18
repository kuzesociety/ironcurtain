import requests
import sys
import json

BASE_URL = "http://127.0.0.1:8000/api"

def test_automation():
    print(f"Checking NBA Schedule at {BASE_URL}/games ...")
    try:
        res = requests.get(f"{BASE_URL}/games")
        games = res.json()
        print(f"Found {len(games)} games.")
        
        if not games:
            print("No games found (might be off-season or error).")
            # If no games, we can't test analysis fully without mocking.
            # But let's see if we get an empty list or error.
            if res.status_code != 200:
                print("Error: Status not 200")
                sys.exit(1)
            return

        # Pick first game
        game = games[0]
        print(f"Testing Analysis for {game['visitor']} @ {game['home']} (ID: {game['game_id']})...")
        
        analyze_url = f"{BASE_URL}/games/{game['game_id']}/analyze"
        params = {
            "home_id": game['home_id'],
            "visitor_id": game['visitor_id']
        }
        
        res_analysis = requests.get(analyze_url, params=params)
        if res_analysis.status_code == 200:
            report = res_analysis.json()
            print("SUCCESS: Analysis Report Generated")
            print(f"Winner Prediction: {report['prediction']['winner']}")
            print(f"Top Play: {report['top_plays'][0]['name']} (Edge: {report['top_plays'][0]['edge']})")
        else:
            print(f"FAILURE: Analysis failed {res_analysis.status_code}")
            print(res_analysis.text)
            sys.exit(1)

    except Exception as e:
        print(f"Test Failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_automation()
