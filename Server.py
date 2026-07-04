import os

from fastmcp import FastMCP
from openai import OpenAI

from document_tool.loaders import PDFLoader, JSONFolderLoader
from document_tool.chunking import TextChunker
from document_tool.embeddings import EmbeddingClient
from document_tool.indexing import FaissIndexBuilder
from document_tool.pipeline import IngestionPipeline
from document_tool.retrieval import Retriever, CatalogAssistant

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

# Process CSV for JSON formats
def processData():
    print("Processing data...")

# Graph data for visualization
def graphData():
    print("Graphing data...")

# Clean the data for analysis
def cleanData():
    print("Cleaning data...")

if __name__ == "__main__":
    mcp.run()