from src.core.analyzer import GameAnalyzer
from src.data.live import LiveDataManager

def debug_game_analysis():
    print("--- Fetching Games ---")
    mgr = LiveDataManager()
    games = mgr.get_todays_games()
    
    if not games:
        print("No games found today.")
        return

    game = games[0]
    print(f"Testing Game: {game['visitor']} @ {game['home']} (ID: {game['game_id']})")
    print(f"Home ID: {game['home_id']}, Visitor ID: {game['visitor_id']}")

    analyzer = GameAnalyzer()
    
    try:
        print("\n--- Running Analysis ---")
        report = analyzer.analyze_game(game['game_id'], game['home_id'], game['visitor_id'])
        print("Analysis Successful")
        print(f"Winner: {report['prediction']['winner']}")
    except Exception as e:
        print(f"ANALYSIS FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_game_analysis()
