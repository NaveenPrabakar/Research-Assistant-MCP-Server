from typing import Literal

import numpy as np
import pandas as pd
from scipy import stats

from state import dataframes


def get_dataframe(data_id: str) -> pd.DataFrame:
    if data_id not in dataframes:
        raise KeyError(f"Data id '{data_id}' is not loaded")
    return dataframes[data_id]


def ensure_numeric(series: pd.Series, name: str) -> pd.Series:
    if not pd.api.types.is_numeric_dtype(series):
        series = pd.to_numeric(series, errors="coerce")
    if series.isna().all():
        raise ValueError(f"Column '{name}' must contain numeric values")
    return series.dropna()


def two_group_split(df: pd.DataFrame, group_col: str, value_col: str) -> tuple[pd.Series, pd.Series]:
    if group_col not in df.columns or value_col not in df.columns:
        raise KeyError(f"Columns '{group_col}' or '{value_col}' not found")
    groups = df[[group_col, value_col]].dropna()
    if groups[group_col].nunique() != 2:
        raise ValueError("Group column must contain exactly two groups")
    values_by_group = [
        ensure_numeric(values[value_col], value_col)
        for _, values in groups.groupby(group_col)
    ]
    return values_by_group[0], values_by_group[1]


def t_test(
    data_id: str,
    x: str,
    y: str,
    paired: bool = False,
    equal_var: bool = True,
) -> str:
    df = get_dataframe(data_id)
    if paired:
        if x not in df.columns or y not in df.columns:
            raise KeyError("Both paired columns must exist")
        a = ensure_numeric(df[x], x)
        b = ensure_numeric(df[y], y)
        if len(a) != len(b):
            raise ValueError("Paired columns must have the same length after dropping missing values")
        statistic, pvalue = stats.ttest_rel(a, b)
        return f"Paired t-test: t={statistic:.4f}, p={pvalue:.4f}, n={len(a)}"

    if y not in df.columns or x not in df.columns:
        raise KeyError("Columns not found in data")

    y_values = df[y].dropna()
    if y_values.nunique() == 2 and not pd.api.types.is_numeric_dtype(y_values):
        group_a, group_b = two_group_split(df, y, x)
    else:
        x_values = df[x].dropna()
        if x_values.nunique() == 2 and not pd.api.types.is_numeric_dtype(x_values):
            group_a, group_b = two_group_split(df, x, y)
        else:
            group_a, group_b = two_group_split(df, y, x)

    statistic, pvalue = stats.ttest_ind(group_a, group_b, equal_var=equal_var)
    return (
        f"Independent t-test: t={statistic:.4f}, p={pvalue:.4f}, "
        f"n1={len(group_a)}, n2={len(group_b)}, equalVar={equal_var}"
    )


def anova(data_id: str, group_column: str, value_column: str) -> str:
    df = get_dataframe(data_id)
    if group_column not in df.columns or value_column not in df.columns:
        raise KeyError("Columns not found in data")
    groups = [
        ensure_numeric(group[value_column], value_column)
        for _, group in df[[group_column, value_column]].dropna().groupby(group_column)
    ]
    if len(groups) < 2:
        raise ValueError("ANOVA requires at least two groups")
    statistic, pvalue = stats.f_oneway(*groups)
    return f"One-way ANOVA: F={statistic:.4f}, p={pvalue:.4f}, k={len(groups)}"


def chi_square(data_id: str, column_a: str, column_b: str) -> str:
    df = get_dataframe(data_id)
    if column_a not in df.columns or column_b not in df.columns:
        raise KeyError("Columns not found in data")
    contingency = pd.crosstab(df[column_a], df[column_b])
    statistic, pvalue, dof, expected = stats.chi2_contingency(contingency)
    return (
        f"Chi-square: chi2={statistic:.4f}, p={pvalue:.4f}, dof={dof}, "
        f"observed={contingency.values.tolist()}, expected={np.round(expected, 3).tolist()}"
    )


def correlation(
    data_id: str,
    x: str,
    y: str,
    method: Literal["pearson", "spearman", "kendall"] = "pearson",
) -> str:
    df = get_dataframe(data_id)
    if x not in df.columns or y not in df.columns:
        raise KeyError("Columns not found in data")
    x_values = ensure_numeric(df[x], x)
    y_values = ensure_numeric(df[y], y)
    if method == "pearson":
        corr, pvalue = stats.pearsonr(x_values, y_values)
    elif method == "spearman":
        corr, pvalue = stats.spearmanr(x_values, y_values)
    elif method == "kendall":
        corr, pvalue = stats.kendalltau(x_values, y_values)
    else:
        raise ValueError("Unsupported correlation method")
    return f"{method.title()} correlation: r={corr:.4f}, p={pvalue:.4f}, n={len(x_values)}"


def confidence_interval(data_id: str, column: str, confidence: float = 0.95) -> str:
    df = get_dataframe(data_id)
    if column not in df.columns:
        raise KeyError(f"Column '{column}' not found")
    values = ensure_numeric(df[column], column)
    n = len(values)
    if n < 2:
        raise ValueError("At least two values are required to compute a confidence interval")
    mean = values.mean()
    sem = stats.sem(values)
    alpha = 1.0 - confidence
    margin = stats.t.ppf(1 - alpha / 2, n - 1) * sem
    return (
        f"{confidence * 100:.1f}% CI for mean: [{mean - margin:.4f}, {mean + margin:.4f}], "
        f"mean={mean:.4f}, n={n}"
    )


def effect_size(
    data_id: str,
    group_column: str,
    value_column: str,
    measure: Literal["cohen", "eta"] = "cohen",
) -> str:
    df = get_dataframe(data_id)
    if group_column not in df.columns or value_column not in df.columns:
        raise KeyError("Columns not found in data")
    groups = list(df[[group_column, value_column]].dropna().groupby(group_column))
    if len(groups) < 2:
        raise ValueError("Effect size requires at least two groups")
    if measure == "cohen":
        if len(groups) != 2:
            raise ValueError("Cohen's d requires exactly two groups")
        _, group_a = groups[0]
        _, group_b = groups[1]
        a = ensure_numeric(group_a[value_column], value_column)
        b = ensure_numeric(group_b[value_column], value_column)
        pooled_sd = np.sqrt(
            ((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1))
            / (len(a) + len(b) - 2)
        )
        d = (a.mean() - b.mean()) / pooled_sd
        return f"Cohen's d = {d:.4f} (n1={len(a)}, n2={len(b)})"
    if measure == "eta":
        values = df[[group_column, value_column]].dropna()
        overall_mean = ensure_numeric(values[value_column], value_column).mean()
        ss_between = sum(
            len(group) * (group[value_column].mean() - overall_mean) ** 2
            for _, group in values.groupby(group_column)
        )
        ss_total = sum((group[value_column] - overall_mean) ** 2 for _, group in values.groupby(group_column))
        eta2 = ss_between / ss_total
        return f"Eta-squared = {eta2:.4f} (k={len(groups)})"
    raise ValueError("Unsupported effect size measure")
