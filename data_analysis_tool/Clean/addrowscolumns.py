import pandas as pd


def addColumn(df: pd.DataFrame, name: str, value) -> pd.DataFrame:
    """Add a column. `value` can be a scalar (broadcast) or a list matching df length."""
    df = df.copy()
    df[name] = value
    return df


def addRow(df: pd.DataFrame, row: dict) -> pd.DataFrame:
    """Append a single row given as a dict of column -> value."""
    return pd.concat([df, pd.DataFrame([row])], ignore_index=True)