from src.data.espn import ESPNDataManager
import json

def verify_search():
    mgr = ESPNDataManager()
    
    print("--- 1. Building/Loading Index ---")
    # This should trigger build if json doesn't exist
    mgr._ensure_player_index()
    print(f"Index Size: {len(mgr.player_index)}")
    
    if len(mgr.player_index) == 0:
        print("ERROR: Index is empty!")
        return

    print("\n--- 2. Searching 'LeBron' ---")
    results = mgr.search_players("LeBron")
    print(json.dumps(results, indent=2))
    assert len(results) >= 1
    assert any(p['name'] == 'LeBron James' for p in results)

    print("\n--- 3. Searching 'Curry' ---")
    results = mgr.search_players("Curry")
    print(json.dumps(results, indent=2))
    # Should have Stephen Curry and Seth Curry (if active)
    assert any(p['name'] == 'Stephen Curry' for p in results)

    print("\n--- 4. Searching 'Wemby' (might fail if nickname) or 'Victor' ---")
    results = mgr.search_players("Victor Wembanyama")
    print(json.dumps(results, indent=2))
    assert len(results) >= 1

if __name__ == "__main__":
    verify_search()
