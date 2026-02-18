import numpy as np
import pandas as pd

def calculate_context_weight(current_pace: float, current_3p: float, 
                             historical_pace: float, historical_3p: float) -> float:
    """
    Calculates the weight for a historical game based on the delta between
    that environment and the upcoming one.
    
    Formula:
    w(i) = exp( - (Delta_Pace^2 / 12.5) ) * exp( - (Delta_3P^2 / 2.0) )
    """
    delta_pace = current_pace - historical_pace
    delta_3p = current_3p - historical_3p
    
    weight_pace = np.exp( - (delta_pace**2) / 12.5 )
    weight_3p = np.exp( - (delta_3p**2) / 2.0 )
    
    return weight_pace * weight_3p

def calculate_weighted_median(data: list, weights: list) -> float:
    """
    Calculates the weighted median of a list of data points.
    """
    if not data:
        return 0.0
    if not weights or len(weights) != len(data):
        return np.median(data)

    # Sort data and weights together based on data
    sorted_indices = np.argsort(data)
    sorted_data = np.array(data)[sorted_indices]
    sorted_weights = np.array(weights)[sorted_indices]
    
    cumulative_weights = np.cumsum(sorted_weights)
    total_weight = cumulative_weights[-1]
    
    # Find the index where cumulative weight crosses half the total weight
    median_idx = np.searchsorted(cumulative_weights, total_weight / 2.0)
    
    # Validation
    if median_idx >= len(sorted_data):
         return sorted_data[-1]

    return float(sorted_data[median_idx])

def apply_contextual_kernel(next_game_scores: list, 
                            next_game_contexts: list,
                            upcoming_context: dict) -> float:
    """
    Applies weights to the next_game_scores using the Kernel formula.
    Returns the Weighted Median (Context Median).
    
    next_game_contexts: List of dicts [{'pace': 98.0, '3p': 12.5}, ...] matching next_game_scores order
    upcoming_context: Dict {'pace': 100.0, '3p': 14.0}
    """
    if not next_game_scores:
        return 0.0
        
    weights = []
    
    if not next_game_contexts or len(next_game_contexts) != len(next_game_scores):
        # Fallback to standard median if context data is missing
        return float(np.median(next_game_scores))

    for ctx in next_game_contexts:
        # Default to 0 delta if key missing (conservative approach)
        h_pace = ctx.get('pace', upcoming_context.get('pace', 0))
        h_3p = ctx.get('3p', upcoming_context.get('3p', 0))
        
        w = calculate_context_weight(
            upcoming_context.get('pace', 0), 
            upcoming_context.get('3p', 0),
            h_pace,
            h_3p
        )
        weights.append(w)
        
    return calculate_weighted_median(next_game_scores, weights)
