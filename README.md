# Research MCP

A local Python-based MCP server for research assistance, document processing, and data analysis.

## Overview

This repository contains a research assistant server built using `fastmcp` and `mcp`. It provides:

- Research article search via Semantic Scholar
- Document ingestion and FAISS indexing
- OCR processing for PDFs and images
- PDF report generation
- Data analysis helpers and machine learning tools
- Video/audio transcription support
- A lightweight local dashboard for status and health checks

## Repository Structure

- `Server.py` — main startup script. Starts the dashboard and runs the MCP instance.
- `mcp_instance.py` — defines the `FastMCP` instance, dashboard HTTP server, and health/summary endpoints.
- `dashboard.html` — browser dashboard UI for monitoring the server.
- `requirements.txt` — Python dependencies.
- `docker-compose.yml` — container orchestration definition.
- `Dockerfile` — image build instructions.
- `data_analysis_tool/` — data loading and analysis utilities.
- `document_tool/` — document ingestion, chunking, indexing, and loaders.
- `Report_tool/` — report modeling, rendering, and PDF writing.
- `Research_Articles_Tool/` — Semantic Scholar integration.
- `OCR_Model/` — OCR extraction and LLM JSON structuring pipeline.
- `Video_Model/` — video/audio transcription helper.
- `tools/` — package-level registration of available tools.
- `tests/` — unit tests for pipeline components.

## Features

- Document loading from PDFs and JSON folders
- OCR fallback for scanned PDFs
- PaddleOCR and Tesseract support
- FAISS index building for retrieval
- Summary report generation to PDF
- Semantic Scholar paper search
- Video/audio transcription via OpenAI Whisper
- Lightweight dashboard with live health/status info

## Requirements

- Python 3.11+ recommended
- `pip` for dependency installation

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment

The server reads these environment variables:

- `OPENAI_API_KEY` — required for OpenAI-based transcription and LLM-driven workflows
- `RESEARCH_MCP_DASHBOARD_PORT` — optional port for the dashboard server (default: `8001`)

## Running Locally

Start the server from the repository root:

```bash
python Server.py
```

This will:

- launch the local dashboard on `http://localhost:8001`
- start the MCP runtime

> Note: `Server.py` currently calls `mcp.run()` with default transport settings. If you want to expose the MCP transport over HTTP on port `8000`, uncomment or change the optional line in `Server.py`:
>
> ```python
> mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)
> ```

## Docker

Build and run the container with Docker Compose:

```bash
docker compose up --build
```

The compose file maps port `8000` on the host to port `8000` in the container. If you use the default `Server.py` configuration, the dashboard will still be available on `8001` inside the container, so you may need to adjust service configuration accordingly.

## Server Endpoints

The dashboard server exposes:

- `GET /` or `/dashboard` or `/dashboard.html` — serves the dashboard UI
- `GET /health` — health check JSON response
- `GET /api/summary` — server summary and capability metadata

## Development Notes

- `state.py` stores temporary in-memory session and index state. It is currently a simple in-process store and can be replaced with Redis or a database later.
- `tools/__init__.py` imports all tool modules to register them with the MCP runtime.
- `document_tool/pipeline.py` wires document loading, chunking, and FAISS index building.

## Usage Examples

### Load a document and build an index

Create a document loader and index builder, then run the ingestion pipeline.

### Generate a report

Use `Report_tool.service.ReportService` and associated renderer/writer classes to assemble notes and write a PDF.

### Transcribe audio/video

Use `Video_Model.transcription.VideoTranscriptService` with an OpenAI API key to transcribe audio and save it as a PDF.

## Testing

Run tests from the repository root:

```bash
python -m pytest tests
```

## Notes

- `paddleocr` and `openai` are optional runtime dependencies depending on the workflows you need.
- `faiss-cpu` is required for document retrieval and indexing.
- Some tools may require additional local binaries, such as Tesseract for `pytesseract`.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

---

If you need help customizing the server transport or dashboard host/port, update `Server.py` and `docker-compose.yml` accordingly.
