import pandas as pd
from pathlib import Path

def load_player_data(csv_path: str) -> pd.DataFrame:
    """
    Loads player gamelog data from a CSV file.
    Expects standard Basketball-Reference column names.
    """
    try:
        df = pd.read_csv(csv_path)
        # Basic validation or cleaning can happen here
        # standardizing column names if necessary
        return df
    except FileNotFoundError:
        raise FileNotFoundError(f"Data file not found at {csv_path}")
    except Exception as e:
        raise RuntimeError(f"Failed to load data: {e}")
