import requests
from nba_api.stats.endpoints import scoreboardv2
from datetime import datetime

# Test direct API connectivity
try:
    print("Attempting to fetch ScoreboardV2...")
    board = scoreboardv2.ScoreboardV2(game_date='2026-02-19', timeout=5)
    print("API Call complete.")
    df = board.game_header.get_data_frame()
    print(f"Games found: {len(df)}")
    print(df)
except Exception as e:
    print(f"API Failed: {e}")
