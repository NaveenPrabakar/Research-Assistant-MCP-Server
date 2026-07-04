import pandas as pd


def deleteColumn(df: pd.DataFrame, name: str) -> pd.DataFrame:
    """Drop a column."""
    return df.drop(columns=[name])


def deleteRow(df: pd.DataFrame, index: int) -> pd.DataFrame:
    """Drop a row by index label."""
    return df.drop(index=index).reset_index(drop=True)