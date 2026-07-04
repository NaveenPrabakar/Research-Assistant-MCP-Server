import pandas as pd


def filterData(df: pd.DataFrame, expr: str) -> pd.DataFrame:
    """Keep rows matching a pandas query expression, e.g. "age > 30 and city == 'Chicago'"."""
    return df.query(expr)