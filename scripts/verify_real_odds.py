import sys
import os
sys.path.append(os.getcwd())

from src.core.analyzer import GameAnalyzer
from src.data.live import LiveDataManager
import json

def verify():
    print("Initializing Analyzer...")
    analyzer = GameAnalyzer()
    data_manager = LiveDataManager()
    
    print("Fetching Today's Games...")
    games = data_manager.get_todays_games()
    
    if not games:
        print("No games found today to verify.")
        return

    target_game = games[0]
    print(f"Analyzing Game: {target_game['visitor']} @ {target_game['home']} (ID: {target_game['game_id']})")
    print(f"Full Names (for API): {target_game.get('visitor_name')} @ {target_game.get('home_name')}")
    
    try:
        report = analyzer.analyze_game(
            target_game['game_id'], 
            target_game['home_id'], 
            target_game['visitor_id']
        )
        
        print("\n--- Analysis Result Sample ---")
        # Check top plays for non-integer lines
        for play in report['top_plays'][:3]:
            print(f"Player: {play['name']}")
            print(f"  Line: {play['market_line']}")
            print(f"  Proj: {play['projection']}")
            print(f"  Edge: {play['edge']}")
            print(f"  Est?: {play['is_estimated']}")
            print("-" * 20)
            
        print("\nVerification Complete.")
        
    except Exception as e:
        print(f"Analysis Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    verify()
