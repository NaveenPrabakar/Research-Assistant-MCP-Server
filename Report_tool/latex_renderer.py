from pylatex import Document, NoEscape, Section

from .escaping import LatexEscaper
from .models import Report
from .renderer import ReportRenderer


class LatexRenderer(ReportRenderer):

    def render(self, report: Report) -> Document:

        doc = Document(documentclass="article")

        doc.packages.append(
            NoEscape(r"\usepackage[margin=1in]{geometry}")
        )

        doc.preamble.append(
            NoEscape(rf"\title{{{LatexEscaper.escape(report.title)}}}")
        )

        doc.preamble.append(NoEscape(r"\date{\today}"))

        doc.append(NoEscape(r"\maketitle"))

        sections = {}

        for note in report.notes:
            sections.setdefault(note.section, []).append(note)

        for section, notes in sections.items():

            with doc.create(
                Section(
                    LatexEscaper.escape(section),
                    numbering=False,
                )
            ):

                for note in notes:
                    doc.append(
                        NoEscape(
                            LatexEscaper.escape(note.content)
                        )
                    )

                    doc.append(NoEscape("\n\n"))

        return doc