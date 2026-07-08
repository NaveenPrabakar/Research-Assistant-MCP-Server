from Report_tool.latex_renderer import LatexRenderer
from Report_tool.repository import NoteRepository
from Report_tool.service import ReportService
from Report_tool.writer import PdfWriter

from mcp_instance import mcp


repository = NoteRepository()

reportService = ReportService(
    repository=repository,
    renderer=LatexRenderer(),
    writer=PdfWriter(),
)


@mcp.tool()
def noteForReport(content: str, section: str = "Notes") -> str:
    """
    Save a piece of information to be included in the next generated report,
    grouped under `section`.
    """
    reportService.addNote(content, section)
    return (
        f"Noted under '{section}' "
        f"({reportService.noteCount()} notes total)"
    )


@mcp.tool()
def clearReportNotes() -> str:
    """
    Discard all notes saved so far without generating a report.
    """
    count = reportService.noteCount()
    reportService.clear()
    return f"Cleared {count} notes"


@mcp.tool()
def generateLatexReport(
    outPath: str,
    title: str = "Research Report",
) -> str:
    """
    Compile all saved notes into a PDF at outPath.
    """
    pdfPath = reportService.generatePdf(title, outPath)
    return f"Report compiled to {pdfPath}"