from pathlib import Path

from Report_tool.latex_renderer import LatexRenderer
from Report_tool.writer import PdfWriter
from Video_Model.transcription import VideoTranscriptService
from mcp_instance import mcp


service = VideoTranscriptService(
    renderer=LatexRenderer(),
    writer=PdfWriter(),
)


@mcp.tool()
def transcribeVideoToPdf(videoPath: str, outPath: str, title: str = "Video Transcript") -> str:
    """
    Transcribe a local audio file with OpenAI Whisper, then save the transcript as a PDF report.
    """
    pdf_path = service.transcribe_to_pdf(videoPath, outPath, title=title)
    return f"Transcript saved to {pdf_path}"
