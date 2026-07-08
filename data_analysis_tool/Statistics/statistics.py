from typing import Literal

import numpy as np
import pandas as pd
from scipy import stats

from state import dataframes


def getDataFrame(dataId: str) -> pd.DataFrame:
    if dataId not in dataframes:
        raise KeyError(f"Data id '{dataId}' is not loaded")
    return dataframes[dataId]


def ensureNumeric(series: pd.Series, name: str) -> pd.Series:
    if not pd.api.types.is_numeric_dtype(series):
        series = pd.to_numeric(series, errors="coerce")
    if series.isna().all():
        raise ValueError(f"Column '{name}' must contain numeric values")
    return series.dropna()


def twoGroupSplit(df: pd.DataFrame, groupCol: str, valueCol: str) -> tuple[pd.Series, pd.Series]:
    if groupCol not in df.columns or valueCol not in df.columns:
        raise KeyError(f"Columns '{groupCol}' or '{valueCol}' not found")
    groups = df[[groupCol, valueCol]].dropna()
    if groups[groupCol].nunique() != 2:
        raise ValueError("Group column must contain exactly two groups")
    valuesByGroup = [
        ensureNumeric(values[valueCol], valueCol)
        for _, values in groups.groupby(groupCol)
    ]
    return valuesByGroup[0], valuesByGroup[1]


def tTest(
    dataId: str,
    x: str,
    y: str,
    paired: bool = False,
    equalVar: bool = True,
) -> str:
    df = getDataFrame(dataId)
    if paired:
        if x not in df.columns or y not in df.columns:
            raise KeyError("Both paired columns must exist")
        a = ensureNumeric(df[x], x)
        b = ensureNumeric(df[y], y)
        if len(a) != len(b):
            raise ValueError("Paired columns must have the same length after dropping missing values")
        statistic, pvalue = stats.ttest_rel(a, b)
        return f"Paired t-test: t={statistic:.4f}, p={pvalue:.4f}, n={len(a)}"

    if y not in df.columns or x not in df.columns:
        raise KeyError("Columns not found in data")

    yValues = df[y].dropna()
    if yValues.nunique() == 2 and not pd.api.types.is_numeric_dtype(yValues):
        groupA, groupB = twoGroupSplit(df, y, x)
    else:
        xValues = df[x].dropna()
        if xValues.nunique() == 2 and not pd.api.types.is_numeric_dtype(xValues):
            groupA, groupB = twoGroupSplit(df, x, y)
        else:
            groupA, groupB = twoGroupSplit(df, y, x)

    statistic, pvalue = stats.ttest_ind(groupA, groupB, equal_var=equalVar)
    return (
        f"Independent t-test: t={statistic:.4f}, p={pvalue:.4f}, "
        f"n1={len(groupA)}, n2={len(groupB)}, equalVar={equalVar}"
    )


def anova(dataId: str, groupColumn: str, valueColumn: str) -> str:
    df = getDataFrame(dataId)
    if groupColumn not in df.columns or valueColumn not in df.columns:
        raise KeyError("Columns not found in data")
    groups = [
        ensureNumeric(group[valueColumn], valueColumn)
        for _, group in df[[groupColumn, valueColumn]].dropna().groupby(groupColumn)
    ]
    if len(groups) < 2:
        raise ValueError("ANOVA requires at least two groups")
    statistic, pvalue = stats.f_oneway(*groups)
    return f"One-way ANOVA: F={statistic:.4f}, p={pvalue:.4f}, k={len(groups)}"


def chiSquare(dataId: str, columnA: str, columnB: str) -> str:
    df = getDataFrame(dataId)
    if columnA not in df.columns or columnB not in df.columns:
        raise KeyError("Columns not found in data")
    contingency = pd.crosstab(df[columnA], df[columnB])
    statistic, pvalue, dof, expected = stats.chi2_contingency(contingency)
    return (
        f"Chi-square: chi2={statistic:.4f}, p={pvalue:.4f}, dof={dof}, "
        f"observed={contingency.values.tolist()}, expected={np.round(expected, 3).tolist()}"
    )


def correlation(
    dataId: str,
    x: str,
    y: str,
    method: Literal["pearson", "spearman", "kendall"] = "pearson",
) -> str:
    df = getDataFrame(dataId)
    if x not in df.columns or y not in df.columns:
        raise KeyError("Columns not found in data")
    xValues = ensureNumeric(df[x], x)
    yValues = ensureNumeric(df[y], y)
    if method == "pearson":
        corr, pvalue = stats.pearsonr(xValues, yValues)
    elif method == "spearman":
        corr, pvalue = stats.spearmanr(xValues, yValues)
    elif method == "kendall":
        corr, pvalue = stats.kendalltau(xValues, yValues)
    else:
        raise ValueError("Unsupported correlation method")
    return f"{method.title()} correlation: r={corr:.4f}, p={pvalue:.4f}, n={len(xValues)}"


def confidenceInterval(dataId: str, column: str, confidence: float = 0.95) -> str:
    df = getDataFrame(dataId)
    if column not in df.columns:
        raise KeyError(f"Column '{column}' not found")
    values = ensureNumeric(df[column], column)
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


def effectSize(
    dataId: str,
    groupColumn: str,
    valueColumn: str,
    measure: Literal["cohen", "eta"] = "cohen",
) -> str:
    df = getDataFrame(dataId)
    if groupColumn not in df.columns or valueColumn not in df.columns:
        raise KeyError("Columns not found in data")
    groups = list(df[[groupColumn, valueColumn]].dropna().groupby(groupColumn))
    if len(groups) < 2:
        raise ValueError("Effect size requires at least two groups")
    if measure == "cohen":
        if len(groups) != 2:
            raise ValueError("Cohen's d requires exactly two groups")
        _, groupA = groups[0]
        _, groupB = groups[1]
        a = ensureNumeric(groupA[valueColumn], valueColumn)
        b = ensureNumeric(groupB[valueColumn], valueColumn)
        pooledSd = np.sqrt(
            ((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1))
            / (len(a) + len(b) - 2)
        )
        d = (a.mean() - b.mean()) / pooledSd
        return f"Cohen's d = {d:.4f} (n1={len(a)}, n2={len(b)})"
    if measure == "eta":
        values = df[[groupColumn, valueColumn]].dropna()
        overallMean = ensureNumeric(values[valueColumn], valueColumn).mean()
        ssBetween = sum(
            len(group) * (group[valueColumn].mean() - overallMean) ** 2
            for _, group in values.groupby(groupColumn)
        )
        ssTotal = sum((group[valueColumn] - overallMean) ** 2 for _, group in values.groupby(groupColumn))
        eta2 = ssBetween / ssTotal
        return f"Eta-squared = {eta2:.4f} (k={len(groups)})"
    raise ValueError("Unsupported effect size measure")
