from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional
import shutil
import tempfile
import os
from pathlib import Path

from src.data.loader import load_player_data
from src.core.engine import get_transition_data, calculate_tier
from src.core.kernel import apply_contextual_kernel
from src.core.verifier import verify_data_integrity
from src.api.schemas import AuditResponse

from src.data.live import LiveDataManager
from src.core.analyzer import GameAnalyzer

router = APIRouter()

# Reload Triggered - Timestamps Active
live_manager = LiveDataManager()
game_analyzer = GameAnalyzer()

@router.get("/games")
def list_games():
    """
    Returns active games for the day.
    """
    return live_manager.get_todays_games()

@router.get("/games/{game_id}/analyze")
def analyze_game_endpoint(game_id: str, home_id: int, visitor_id: int):
    """
    Triggers full audit for the game.
    """
    try:
        report = game_analyzer.analyze_game(game_id, home_id, visitor_id)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/player/{player_id}/audit")
def analyze_player_endpoint(player_id: int, opponent_id: int, backtrack: int = 0):
    """
    Analyzes a specific player with optional backtracking.
    """
    try:
        # Fetch player info to get the name
        player_info = live_manager.get_player_info(player_id)
        
        # We need a 'player' dict for the analyzer.
        # Ideally we'd fetch name/id from roster, but for speed we might just need ID.
        player_dict = {
            "id": player_id,
            "name": player_info.get("name", "Unknown"),
            "team": player_info.get("team", "UNK")
        }

        # Upcoming Context
        if backtrack == 0:
            if opponent_id == 0:
                 # Try to find upcoming game? Or use dummy.
                 # Analyzer checks specific keys.
                 upcoming_context = {"DEF_RTG": 112.0, "PACE": 98.0} # League Average Defaults
            else:
                 upcoming_context = game_analyzer._get_cached_team_stats(opponent_id, 2026)
        else:
            upcoming_context = {} # Will be overwritten by historical
            
        result = game_analyzer._analyze_player(player_dict, upcoming_context, backtrack)
        
        # Result should be a dict now. Raising error handled by try/except block if it propagates?
        # partial fix: _analyze_player raises ValueError now.
        
        # Ensure name is in result if analyzer didn't put it (it should, from input)
        if 'name' not in result:
             result['name'] = player_dict['name']
            
        return result
        
    except ValueError as ve:
         raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
         raise HTTPException(status_code=500, detail=str(e))
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/audit", response_model=AuditResponse)
async def run_audit(
    player_name: str = Form(...),
    recent_points: int = Form(...),
    market_line: float = Form(...),
    pace: float = Form(100.0),
    three_p: float = Form(12.0),
    expected_games: int = Form(0),
    file: Optional[UploadFile] = File(None),
    file_path: Optional[str] = Form(None)
):
    """
    Executes the Iron-Curtain Audit.
    Accepts either an uploaded CSV file OR a server-side file path.
    """
    
    temp_file_path = None
    
    try:
        # 1. Handle File Input
        if file:
            # Save uploaded file to temp
            with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
                shutil.copyfileobj(file.file, tmp)
                temp_file_path = tmp.name
            data_source = temp_file_path
        elif file_path:
            # Use server-side path (e.g., "data/sample_lebron.csv")
            data_source = file_path
        else:
            raise HTTPException(status_code=400, detail="Must provide either a file upload or a file_path.")

        # 2. Load and Verify Data
        try:
            df = load_player_data(data_source)
            if expected_games > 0:
                verify_data_integrity(df, expected_games)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Data Error: {str(e)}")

        # 3. Transition Engine
        next_game_scores = get_transition_data(df, recent_points)
        sample_size = len(next_game_scores)
        
        if sample_size == 0:
             raise HTTPException(status_code=404, detail="No historical matches found for this scoring output.")

        # 4. Contextual Kernel
        # (MVP simulation as per CLI)
        next_game_contexts = [] 
        upcoming_context = {"pace": pace, "3p": three_p}
        context_median = apply_contextual_kernel(next_game_scores, next_game_contexts, upcoming_context)

        # 5. Logic & Tiers
        edge = context_median - market_line
        tier = calculate_tier(abs(edge), sample_size)
        
        risk_msg = "HIGH RISK / LOW VARIANCE PROFILE"
        if tier == "S":
            risk_msg = "IRON-CLAD PLAY (Tier S)"
        elif tier == "A":
             risk_msg = "MODERATE PLAY (Tier A)"

        return AuditResponse(
            player_name=player_name,
            recent_points=recent_points,
            market_line=market_line,
            context_median=round(context_median, 2),
            edge=round(edge, 2),
            sample_size=sample_size,
            tier=tier,
            risk_message=risk_msg
        )

    finally:
        # Cleanup temp file
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)
@router.get("/players/search")
def search_players_endpoint(query: str):
    """
    Searches for players via ESPN API (Local Index).
    """
    if not query or len(query) < 2:
        return []
    
    # Use the shared live_manager instance to utilize the cached player index
    return live_manager.search_players(query)
