import pandas as pd
import json


def save_parquet(df: pd.DataFrame, filepath: str):
    """Save a DataFrame to a Parquet file."""
    df.to_parquet(filepath, index=False)


def save_json(data, filepath):
    """Save data to a JSON file."""
    with open(filepath, "w") as f:
        json.dump(data, f, indent=4)


def _to_unix_ts(dt: pd.Timestamp) -> int:
    """Convert 'YYYY-MM-DD' to UTC Unix timestamp."""
    return int(dt.timestamp() * 1000)
