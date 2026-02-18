from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class GameLog(BaseModel):
    date: date
    team: str
    opponent: str
    points: int
    minutes: float
    fg_made: int
    fg_attempted: int
    three_p_made: int
    three_p_attempted: int
    plus_minus: int
    # Add other fields as necessary from typical box scores

class Player(BaseModel):
    name: str
    games: List[GameLog] = []

class AuditResult(BaseModel):
    player_name: str
    target_points: int
    next_game_projections: List[int]
    market_line: float
    context_median: float
    edge: float
    tier: str
    sample_size: int
    risk_profile: str
