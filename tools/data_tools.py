from data_analysis_tool.process import loadData
from data_analysis_tool.Clean.filterdata import filterData
from data_analysis_tool.Clean.addrowscolumns import addColumn, addRow
from data_analysis_tool.Clean.deleterowscolumns import deleteColumn, deleteRow
from data_analysis_tool.Graph.barchart import BarChart
from data_analysis_tool.Graph.linechart import LineChart
from data_analysis_tool.Graph.piechart import PieChart
from data_analysis_tool.Graph.boxplot import BoxPlot
from data_analysis_tool.Graph.heatmap import HeatMap

from mcp_instance import mcp
from state import dataframes, preview


@mcp.tool()
def processData(path: str) -> str:
    """Load a CSV or JSON file into memory. Use `path` as dataId in later calls."""
    dataframes[path] = loadData(path)
    return f"Loaded {path} — {preview(dataframes[path])}"


@mcp.tool()
def filterRows(dataId: str, expr: str) -> str:
    """Keep rows matching a pandas query expression, e.g. "age > 30"."""
    dataframes[dataId] = filterData(dataframes[dataId], expr)
    return preview(dataframes[dataId])


@mcp.tool()
def addDataColumn(dataId: str, name: str, value) -> str:
    """Add a column. `value` can be a single value or list matching row count."""
    dataframes[dataId] = addColumn(dataframes[dataId], name, value)
    return preview(dataframes[dataId])


@mcp.tool()
def addDataRow(dataId: str, row: dict) -> str:
    """Append a row given as a dict of column -> value."""
    dataframes[dataId] = addRow(dataframes[dataId], row)
    return preview(dataframes[dataId])


@mcp.tool()
def deleteDataColumn(dataId: str, name: str) -> str:
    """Drop a column."""
    dataframes[dataId] = deleteColumn(dataframes[dataId], name)
    return preview(dataframes[dataId])


@mcp.tool()
def deleteDataRow(dataId: str, index: int) -> str:
    """Drop a row by index."""
    dataframes[dataId] = deleteRow(dataframes[dataId], index)
    return preview(dataframes[dataId])


@mcp.tool()
def barChart(dataId: str, x: str, y: str, outPath: str) -> str:
    """Render a bar chart and save it to outPath. Provide the same location as the data as the output path, e.g. if the data is in /tmp/data.csv, use /tmp/boxplot.png for the output path."""
    return BarChart().save(dataframes[dataId], outPath, x=x, y=y)


@mcp.tool()
def lineChart(dataId: str, x: str, y: str, outPath: str) -> str:
    """Render a line chart and save it to outPath. Provide the same location as the data as the output path, e.g. if the data is in /tmp/data.csv, use /tmp/boxplot.png for the output path."""
    return LineChart().save(dataframes[dataId], outPath, x=x, y=y)


@mcp.tool()
def pieChart(dataId: str, values: str, labels: str, outPath: str) -> str:
    """Render a pie chart and save it to outPath. Provide the same location as the data as the output path, e.g. if the data is in /tmp/data.csv, use /tmp/boxplot.png for the output path."""
    return PieChart().save(dataframes[dataId], outPath, values=values, labels=labels)


@mcp.tool()
def boxPlot(dataId: str, columns: list[str], outPath: str) -> str:
    """Render a box plot over one or more columns and save it to outPath. Provide the same location as the data as the output path, e.g. if the data is in /tmp/data.csv, use /tmp/boxplot.png for the output path."""
    return BoxPlot().save(dataframes[dataId], outPath, columns=columns)


@mcp.tool()
def heatMap(dataId: str, outPath: str) -> str:
    """Render a correlation heatmap over numeric columns and save it to outPath. Provide the same location as the data as the output path, e.g. if the data is in /tmp/data.csv, use /tmp/boxplot.png for the output path."""
    return HeatMap().save(dataframes[dataId], outPath)