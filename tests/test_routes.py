
import sys
import os

# Add src to path
# Add project root to path (2 levels up: tests -> iron_curtain)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_routes():
    print("Testing /api/games...")
    response = client.get("/api/games")
    print(f"/api/games Status: {response.status_code}")
    
    print("\nTesting /api/player/{id}/audit...")
    # Use a mock ID. The handler might fail logic (404/500/400), but checking for 404 "Not Found" vs 404 "Player analysis failed"
    # Routes returns 404 "Player analysis failed" if player not found.
    # Standard FastAPI 404 "Not Found" means route missing.
    
    response = client.get("/api/player/4432816/audit?opponent_id=1&backtrack=1")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == "__main__":
    test_routes()
