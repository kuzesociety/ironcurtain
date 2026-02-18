from pydantic import BaseModel
from typing import List, Optional

class AuditRequest(BaseModel):
    player_name: str
    recent_points: int
    market_line: float
    pace: float = 100.0
    three_p: float = 12.0
    expected_games: int = 0
    # For MVP, we might handle file upload separately in the endpoint, 
    # or pass a file_path if running locally. 
    # Let's support file_path for server-side files (demo mode)
    file_path: Optional[str] = None

class AuditResponse(BaseModel):
    player_name: str
    recent_points: int
    market_line: float
    context_median: float
    edge: float
    sample_size: int
    tier: str
    risk_message: str
