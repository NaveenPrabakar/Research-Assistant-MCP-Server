import json
import os

from openai import OpenAI

from document_tool.loaders import PDFLoader, JSONFolderLoader
from document_tool.chunking import TextChunker
from document_tool.embeddings import EmbeddingClient
from document_tool.indexing import FaissIndexBuilder
from document_tool.pipeline import IngestionPipeline
from document_tool.retrieval import Retriever, CatalogAssistant
from OCR_Model import OCRToJSONPipeline, PaddleOCRExtractor, LLMJSONFormatter

from mcp_instance import mcp
from state import sessions

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY")) if os.getenv("OPENAI_API_KEY") else OpenAI()
embedder = EmbeddingClient(client)
indexBuilder = FaissIndexBuilder(embedder)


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


@mcp.tool()
def ocrToJson(path: str) -> str:
    """Run OCR on an image or PDF and convert the extracted text into a JSON payload."""
    pipeline = OCRToJSONPipeline(
        extractor=PaddleOCRExtractor(),
        formatter=LLMJSONFormatter(client=client, model="gpt-4o-mini"),
    )
    payload = pipeline.run(path)
    return json.dumps(payload, indent=2)