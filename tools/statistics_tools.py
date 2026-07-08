from typing import Literal

from data_analysis_tool.Statistics.statistics import (
    anova as anovaImpl,
    chiSquare as chiSquareImpl,
    confidenceInterval as confidenceIntervalImpl,
    correlation as correlationImpl,
    effectSize as effectSizeImpl,
    tTest as tTestImpl,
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
    return tTestImpl(dataId, x, y, paired=paired, equalVar=equalVar)


@mcp.tool()
def anova(dataId: str, groupColumn: str, valueColumn: str) -> str:
    return anovaImpl(dataId, groupColumn, valueColumn)


@mcp.tool()
def chiSquare(dataId: str, columnA: str, columnB: str) -> str:
    return chiSquareImpl(dataId, columnA, columnB)


@mcp.tool()
def correlation(
    dataId: str,
    x: str,
    y: str,
    method: Literal["pearson", "spearman", "kendall"] = "pearson",
) -> str:
    return correlationImpl(dataId, x, y, method=method)


@mcp.tool()
def confidenceInterval(
    dataId: str,
    column: str,
    confidence: float = 0.95,
) -> str:
    return confidenceIntervalImpl(dataId, column, confidence=confidence)


@mcp.tool()
def effectSize(
    dataId: str,
    groupColumn: str,
    valueColumn: str,
    measure: Literal["cohen", "eta"] = "cohen",
) -> str:
    return effectSizeImpl(dataId, groupColumn, valueColumn, measure=measure)
