from src.core.analyzer import GameAnalyzer
from src.data.live import LiveDataManager
import json

def debug_analysis():
    print("--- Initializing Analyzer ---")
    analyzer = GameAnalyzer()
    mgr = LiveDataManager()
    
    # Ensure index
    mgr._ensure_player_index()
    
    # 1. Test LeBron (High Volume, Should Pass)
    print("\n--- Testing LeBron James (ID: 1966) ---")
    player_lbj = {"id": 1966, "name": "LeBron James"}
    ctx = {"pace": 100.0, "3p": 12.0}
    
    try:
        res = analyzer._analyze_player(player_lbj, ctx)
        if res:
            print("SUCCESS: LeBron analyzed.")
            print(f"Projection: {res.get('projection')}")
        else:
            print("FAILURE: LeBron returned None.")
            # Let's try to debug WHY by manually checking gamelog
            df = mgr.get_player_gamelog(1966)
            print(f"Gamelog Size: {len(df)}")
            if not df.empty:
                print(f"Season Avg: {df['PTS'].mean()}")
                print(f"Recent Points: {df.iloc[0]['PTS']}")
    except Exception as e:
        print(f"EXCEPTION: {e}")

    # 2. Test a Bench Player / Low Volume
    # Let's search for one
    print("\n--- Testing Generic Bench Player ---")
    # Finding a player via search for "Bronny" or similar low volume? 
    # Or just picking a random ID from index.
    import random
    if mgr.player_index:
        # Try to find someone likely to fail < 6.0 ppg
        # We don't have stats in index, so just pick randoms
        for _ in range(3):
            p = random.choice(mgr.player_index)
            print(f"Testing {p['name']} (ID: {p['id']})")
            res = analyzer._analyze_player(p, ctx)
            if res:
                print(f" -> SUCCESS: {res.get('projection')}")
            else:
                print(f" -> FAILURE: Returned None")
                # Dig deeper
                df = mgr.get_player_gamelog(p['id'])
                if df.empty:
                    print("   -> Empty Gamelog")
                else:
                    avg = df['PTS'].mean()
                    print(f"   -> Avg PPG: {avg:.2f}")

if __name__ == "__main__":
    debug_analysis()
