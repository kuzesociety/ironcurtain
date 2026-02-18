import sys
import os
import time
sys.path.append(os.getcwd())

from src.data.live import LiveDataManager

def verify_performance():
    print("Initializing LiveDataManager...")
    start_init = time.time()
    manager = LiveDataManager()
    print(f"Init Time: {time.time() - start_init:.4f}s")
    
    print("\nFetching Today's Games (This is what /api/games does)...")
    start_fetch = time.time()
    games = manager.get_todays_games(days_ahead=5)
    duration = time.time() - start_fetch
    
    print(f"\nFetch Complete.")
    print(f"Time Taken: {duration:.4f} seconds")
    print(f"Games Found: {len(games)}")
    
    if duration > 5.0:
        print("\n[WARNING] Fetch took longer than 5 seconds!")
        print("This confirms the lag is in the ESPN API calls.")
    else:
        print("\n[INFO] Performance seems fine from here.")

if __name__ == "__main__":
    verify_performance()
