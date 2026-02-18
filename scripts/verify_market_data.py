import sys
import os

# Add src to path
sys.path.append(os.path.abspath("."))

from src.data.market import MarketDataService

def verify_market_service():
    print("--- Verifying Market Data Service ---")
    service = MarketDataService()
    
    # Test normalization
    print("\n[1] Testing Name Normalization")
    name1 = "Luka Doncic"
    name2 = "Luka Dončić"
    norm1 = service._normalize_name(name1)
    norm2 = service._normalize_name(name2)
    print(f"'{name1}' -> '{norm1}'")
    try:
        print(f"'{name2}' -> '{norm2}'".encode('utf-8', errors='replace').decode('utf-8'))
    except Exception:
        print("Could not print name2 safely")
    assert norm1 == "luka doncic"
    # Note: simple replace might not handle all unicode, but let's check basic stripping
    
    # Test Player Props Fetching (Live/Mock)
    print("\n[2] Testing Player Props (Live/Mock)")
    # We need a real game meta to trigger logic, or we can mock it
    # Use a dummy game that likely doesn't exist to force fallback/logging check
    game_meta = {
        "home_team": "Test Home", 
        "visitor_team": "Test Visitor", 
        "date": "2026-02-18"
    }
    
    player_name = "LeBron James"
    recent_avg = 25.5
    
    print(f"Fetching props for {player_name}...")
    result = service.get_player_props(player_name, recent_avg, game_meta)
    
    print("Result:")
    print(result)
    
    # Check if is_estimated is set correctly (should be True for this dummy game)
    if result['is_estimated']:
        print("SUCCESS: correctly identified as estimated/mock.")
    else:
        print("WARNING: identified as real? (Unexpected for dummy game)")
        
    print("\n--- Verification Complete ---")

if __name__ == "__main__":
    verify_market_service()
