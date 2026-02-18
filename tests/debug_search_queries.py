
from src.data.espn import ESPNDataManager
import json

dm = ESPNDataManager()

queries = ["LeBron", "Giannis", "Curry", "Jocic", "Wembanyama"]

for q in queries:
    print(f"\n--- Searching for '{q}' ---")
    results = dm.search_players(q)
    print(json.dumps(results, indent=2))
