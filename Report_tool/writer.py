from pathlib import Path

from pylatex import Document


class PdfWriter:

    def write(
        self,
        document: Document,
        output: str | Path,
    ) -> Path:

        output = Path(output)

        output.parent.mkdir(parents=True, exist_ok=True)

        document.default_filepath = str(output.with_suffix(""))

        document.generate_pdf(
            clean=False,
            clean_tex=False,
            compiler="pdflatex",
        )

        return output.with_suffix(".pdf")