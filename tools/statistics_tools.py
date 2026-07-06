from typing import Literal

from data_analysis_tool.Statistics.statistics import (
    anova as anova_impl,
    chi_square as chi_square_impl,
    confidence_interval as confidence_interval_impl,
    correlation as correlation_impl,
    effect_size as effect_size_impl,
    t_test as t_test_impl,
)
from mcp_instance import mcp


@mcp.tool()
def tTest(
    dataId: str,
    x: str,
    y: str,
    paired: bool = False,
    equalVar: bool = True,
) -> str:
    return t_test_impl(dataId, x, y, paired=paired, equal_var=equalVar)


@mcp.tool()
def anova(dataId: str, groupColumn: str, valueColumn: str) -> str:
    return anova_impl(dataId, groupColumn, valueColumn)


@mcp.tool()
def chiSquare(dataId: str, columnA: str, columnB: str) -> str:
    return chi_square_impl(dataId, columnA, columnB)


@mcp.tool()
def correlation(
    dataId: str,
    x: str,
    y: str,
    method: Literal["pearson", "spearman", "kendall"] = "pearson",
) -> str:
    return correlation_impl(dataId, x, y, method=method)


@mcp.tool()
def confidenceInterval(
    dataId: str,
    column: str,
    confidence: float = 0.95,
) -> str:
    return confidence_interval_impl(dataId, column, confidence=confidence)


@mcp.tool()
def effectSize(
    dataId: str,
    groupColumn: str,
    valueColumn: str,
    measure: Literal["cohen", "eta"] = "cohen",
) -> str:
    return effect_size_impl(dataId, groupColumn, valueColumn, measure=measure)
