import pandas as pd
import numpy as np
from typing import List

def get_transition_data(df: pd.DataFrame, recent_points: int) -> List[int]:
    """
    Finds scenarios where the player scored 'recent_points' and returns
    the points scored in the *next* game.
    
    Implements Adaptive Clustering: If sample size < 12, expands search to +/- 2 points.
    """
    
    # Ensure dataframe is sorted by date (ascending) to correctly find 'next' game
    # Assuming 'Date' column exists and is parseable, or data is already in order.
    # For MVP we assume data is sorted descending (newest first) or ascending.
    # standard BBRef is Newest First. We need to be careful.
    # Let's verify sort order. If Date exists, sort by Date.
    
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.sort_values('Date', ascending=True).reset_index(drop=True)
    
    # Phase 1: Exact Match
    matches = df[df['PTS'] == recent_points]
    
    clustering_info = "Exact"
    
    # Adaptive Clustering
    if len(matches) < 12:
        # Expand range to +/- 2
        lower_bound = recent_points - 2
        upper_bound = recent_points + 2
        matches = df[(df['PTS'] >= lower_bound) & (df['PTS'] <= upper_bound)]
        clustering_info = f"Clustered (+/- 2)"
        
    indices = matches.index.tolist()
    next_game_data = []
    
    for i in indices:
        if i + 1 < len(df):
            row = df.iloc[i + 1]
            next_game_data.append({
                "score": int(row['PTS']),
                "opponent_id": row.get('OpponentID', '0'),
                "season": int(row.get('Season', 2026)) 
            })
            
    return {
        "data": next_game_data,
        "type": clustering_info
    }

def calculate_tier(edge: float, sample_size: int) -> str:
    """
    Determines the Tier (S, A, B) based on Edge and Sample Size.
    """
    if edge >= 4.5 and sample_size >= 15:
        return "S"
    elif edge >= 3.5 and sample_size >= 10:
        return "A"
    elif edge >= 3.0:
        return "B"
    else:
        return "Unranked"
