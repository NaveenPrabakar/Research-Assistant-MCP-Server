import pandas as pd


def loadData(path: str) -> pd.DataFrame:
    """Load a CSV or JSON file into a DataFrame. Format is picked by extension."""
    return pd.read_json(path) if path.endswith(".json") else pd.read_csv(path)