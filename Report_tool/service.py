from .models import Note, Report
from .renderer import ReportRenderer
from .repository import NoteRepository
from .writer import PdfWriter


class ReportService:
    ...
    def __init__(
        self,
        repository: NoteRepository,
        renderer: ReportRenderer,
        writer: PdfWriter,
    ):
        self.repository = repository
        self.renderer = renderer
        self.writer = writer

    def addNote(self, content: str, section: str = "Notes") -> None:
        self.repository.add(Note(section, content))

    def clear(self) -> None:
        self.repository.clear()

    def noteCount(self) -> int:
        return len(self.repository.all())

    def generatePdf(self, title: str, output: str):
        report = Report(title, self.repository.all())
        document = self.renderer.render(report)
        return self.writer.write(document, output)