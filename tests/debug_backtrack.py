
import sys
import os

# Add src to path
# Add src to path (2 levels up)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.analyzer import GameAnalyzer
from src.data.live import LiveDataManager

def debug_backtrack():
    print("Initializing Analyzer...")
    analyzer = GameAnalyzer()
    live = LiveDataManager()
    
    print("Fetching active games to find a player...")
    games = live.get_todays_games()
    
    if not games:
        print("No games found today. Cannot fetch roster.")
        return

    game = games[0]
    home_id = int(game['home_id'])
    visitor_id = int(game['visitor_id'])
    
    print(f"Targeting Game: {game['visitor']} @ {game['home']}")
    
    # Get Roster
    print(f"Fetching roster for {home_id}...")
    roster = analyzer.data_manager.get_team_roster(home_id)
    
    if not roster:
        print("Empty roster.")
        return
        
    target_player = roster[0]
    player_id = target_player['id']
    player_name = target_player['name']
    
    print(f"Testing Backtrack for Player: {player_name} (ID: {player_id})")
    
    # 1. Manually fetch gamelog to inspect
    df = analyzer.data_manager.get_player_gamelog(player_id)
    if not df.empty:
        print("\n--- Gamelog Columns ---")
        print(df.columns)
        print("\n--- Top 5 Rows (Should be API Order - Newest First?) ---")
        print(df[['Date', 'Opponent', 'PTS']].head(5))
    
    # Simulate the API Call with Unknown Name (as per routes.py)
    print("\n--- Running Backtrack=1 with Name='Unknown' ---")
    try:
        # For backtrack>0, upcoming_context in routes.py is passed as {}
        # because the analyzer fetches historical context.
        result = analyzer._analyze_player({"id": player_id, "name": "Unknown"}, {}, backtrack=1)
        print("Result:", result)
    except Exception as e:
        print("ERROR:", e)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_backtrack()
