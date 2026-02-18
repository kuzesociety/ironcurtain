import requests

def verify():
    # 1. List Games
    print("Checking Games List...")
    r = requests.get("http://127.0.0.1:8000/api/games")
    games = r.json()
    print(f"Games Found: {len(games)}")
    if games:
        g = games[0]
        print(f"Game: {g['visitor']} @ {g['home']} ({g['date']})")
        
        # 2. Analyze (Trigger Roster/Gamelog fetch via ESPN)
        print(f"\nAnalyzing {g['game_id']}...")
        url = f"http://127.0.0.1:8000/api/games/{g['game_id']}/analyze?home_id={g['home_id']}&visitor_id={g['visitor_id']}"
        r = requests.get(url)
        res = r.json()
        
        players = res['home_team']['players']
        print(f"Home Players Analyzed: {len(players)}")
        if players:
            p = players[0]
            print(f"Player: {p['name']}")
            print(f"Proj: {p['projection']}, Line: {p['market_line']}")
            print(f"Visual: {p.get('formula', 'N/A')}")

if __name__ == "__main__":
    verify()
