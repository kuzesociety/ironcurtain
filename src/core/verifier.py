import pandas as pd

class VerificationError(Exception):
    pass

def verify_data_integrity(df: pd.DataFrame, expected_total_games: int) -> bool:
    """
    Checks if the local dataframe row count matches the expected total games derived from an external source.
    Returns True if valid. Raises VerificationError if invalid.
    """
    local_count = len(df)
    
    if local_count < expected_total_games:
        raise VerificationError(
            f"DATA FAIL-SAFE TRIGGERED: Local count {local_count} < Expected {expected_total_games}. "
            "Data may be incomplete."
        )
    
    return True
