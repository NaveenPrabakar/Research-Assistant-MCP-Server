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

    def add_note(self, content: str, section: str = "Notes") -> None:
        self.repository.add(Note(section, content))

    def clear(self) -> None:
        self.repository.clear()

    def note_count(self) -> int:
        return len(self.repository.all())

    def generate_pdf(self, title: str, output: str):
        report = Report(title, self.repository.all())
        document = self.renderer.render(report)
        return self.writer.write(document, output)