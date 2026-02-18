from src.data.live import LiveDataManager
import json

def verify():
    print("--- Verifying Odds Integration ---")
    mgr = LiveDataManager()
    games = mgr.get_todays_games()
    
    print(f"Fetched {len(games)} games.")
    
    match_with_odds = 0
    for g in games:
        print(f"\nGame: {g['visitor']} @ {g['home']} ({g['date']})")
        if 'odds' in g:
            print(f"Odds Keys: {list(g['odds'].keys())}")
            # Check if values are not N/A
            o = g['odds']
            has_val = any(v != 'N/A' for v in o.values())
            if has_val:
                print(" -> VALID ODDS DATA DETECTED")
                match_with_odds += 1
                # Print sample
                print(f" -> Spread Home Current: {o.get('spread_home_current')}")
                print(f" -> ML Home Current: {o.get('ml_home_current')}")
                # Debug internals
                if 'odds' in g:
                    # We need to access the RAW odds object from the manager... 
                    # but get_todays_games returns a processed dict where 'odds' is the result dict.
                    # Ah! 'g' is the processed game dict. g['odds'] IS the dictionary we built in espn.py.
                    # It does NOT contain the raw 'home' key anymore!
                    # I cannot inspect the raw 'o' from here because LiveDataManager swallows it.
                    pass
                
                # To debug, I need to see what espn.py sees.
                # So I have to modify espn.py to print debug info.
                pass
            else:
                print(" -> Odds dict present but empty/N/A")
        else:
            print(" -> NO 'odds' KEY in dict")

    print(f"\nSummary: {match_with_odds}/{len(games)} games have odds data.")

if __name__ == "__main__":
    verify()
