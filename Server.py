import os

from fastmcp import FastMCP
from openai import OpenAI

from document_tool.loaders import PDFLoader, JSONFolderLoader
from document_tool.chunking import TextChunker
from document_tool.embeddings import EmbeddingClient
from document_tool.indexing import FaissIndexBuilder
from document_tool.pipeline import IngestionPipeline
from document_tool.retrieval import Retriever, CatalogAssistant
from data_analysis_tool.process import loadData
from data_analysis_tool.Clean.filterdata import filterData
from data_analysis_tool.Clean.addrowscolumns import addColumn, addRow
from data_analysis_tool.Clean.deleterowscolumns import deleteColumn, deleteRow
from data_analysis_tool.Graph.barchart import BarChart
from data_analysis_tool.Graph.linechart import LineChart
from data_analysis_tool.Graph.piechart import PieChart
from data_analysis_tool.Graph.boxplot import BoxPlot
from data_analysis_tool.Graph.heatmap import HeatMap

mcp = FastMCP("Research Assistant")


# Intialization for the document tools
client = OpenAI()
embedder = EmbeddingClient(client)
indexBuilder = FaissIndexBuilder(embedder)


# Temporary for now, will be replaced by redis or a database in the future
sessions = {}

# The tool processes a document and stores the index and records in memory for later retrieval. The docId is the path to the document.
@mcp.tool()
def processDocument(path: str) -> str:
    """Ingest a PDF file or a folder of JSON files into a searchable index."""
    if path.endswith(".pdf"):
        pipeline = IngestionPipeline(PDFLoader(), indexBuilder)
    else:
        pipeline = IngestionPipeline(JSONFolderLoader(), indexBuilder, chunker=TextChunker())

    index, records = pipeline.run(path, f"{path}.index", f"{path}.metadata.pkl")
    sessions[path] = {"index": index, "records": records}
    return f"Ingested {len(records)} record(s) from {path}. Use docId='{path}' to query it."

# The tool queries a previously processed document using the docId (which is the path passed to processDocument). It uses the Retriever and CatalogAssistant to answer the question.
@mcp.tool()
def queryDocument(question: str, docId: str) -> str:
    """Answer a question against a previously processed document (docId is the path passed to processDocument)."""
    session = sessions.get(docId)
    if session is None:
        available = ", ".join(sessions.keys()) or "none yet"
        return f"No document processed for '{docId}'. Processed docs: {available}"

    retriever = Retriever(session["index"], session["records"], embedder)
    assistant = CatalogAssistant(retriever, client, model="gpt-4o-mini")
    return assistant.ask(question)

dataframes = {}  # dataId -> DataFrame, same pattern as `sessions` above

def preview(df):
    return f"{len(df)} rows x {len(df.columns)} cols: {list(df.columns)}"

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

if __name__ == "__main__":
    mcp.run()