from fastmcp import FastMCP
from mcp.types import Icon
from fastmcp.utilities.types import Image
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

icon_data_uri = None
if Image is not None:
    try:
        icon_data_uri = Image(path=".Image/logo.png").to_data_uri()
    except Exception:
        icon_data_uri = None

mcp = FastMCP(
    name="Research Assistant",
    icons=[Icon(src=icon_data_uri, mimeType="image/png", sizes=["48x48"])] if icon_data_uri else [],
)

SERVER_START_TIME = time.time()
DASHBOARD_PORT = int(os.getenv("RESEARCH_MCP_DASHBOARD_PORT", "8001"))


class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in {"/", "/dashboard", "/dashboard.html"}:
            self._send_html("dashboard.html")
        elif self.path == "/health":
            self._send_json({"status": "running", "name": mcp.name})
        elif self.path == "/api/summary":
            self._send_json(
                {
                    "status": "running",
                    "name": mcp.name,
                    "transport": "streamable-http",
                    "dashboard_port": DASHBOARD_PORT,
                    "uptime_seconds": int(time.time() - SERVER_START_TIME),
                    "capabilities": [
                        "Research article search",
                        "Document indexing",
                        "RAG retrieval",
                        "OCR and document processing",
                        "Report generation",
                        "Statistical analysis",
                    ],
                }
            )
        else:
            self._send_json({"error": "not found"}, status=404)

    def log_message(self, format, *args):
        return

    def _send_html(self, filename):
        path = Path(__file__).resolve().parent / filename
        if not path.exists():
            self._send_json({"error": "dashboard not found"}, status=404)
            return
        html = path.read_text(encoding="utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html.encode("utf-8"))))
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def start_dashboard_server():
    server = ThreadingHTTPServer(("0.0.0.0", DASHBOARD_PORT), DashboardHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


if __name__ == "__main__":
    start_dashboard_server()
    mcp.run()