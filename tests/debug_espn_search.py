
from src.data.espn import ESPNDataManager

dm = ESPNDataManager()
print("Searching for 'LeBron'...")
results = dm.search_players("LeBron")
print(results)
