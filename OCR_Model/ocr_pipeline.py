import json
import os
import re
import tempfile
from typing import Any

import fitz


def getPaddleOcrClass():
    try:
        from paddleocr import PaddleOCR
    except Exception:
        return None
    return PaddleOCR


class PaddleOCRExtractor:
    """Extracts text from PDFs or images using PaddleOCR when available."""

    def __init__(self, lang: str = "en"):
        self.lang = lang
        self.ocr = None
        paddleOcrClass = getPaddleOcrClass()
        if paddleOcrClass is not None:
            try:
                self.ocr = paddleOcrClass(use_angle_cls=True, lang=lang)
            except Exception:
                self.ocr = None

    def extractText(self, imagePath: str) -> str:
        if self.ocr is None:
            return ""
        try:
            result = self.ocr.ocr(imagePath, cls=True)
            lines = []
            for line in result[0] if result else []:
                text = line[1][0]
                if text:
                    lines.append(text)
            return "\n".join(lines)
        except Exception:
            return ""

    def extractFromPdf(self, pdfPath: str) -> str:
        doc = fitz.open(pdfPath)
        pages = []
        for index in range(doc.page_count):
            page = doc.load_page(index)
            pageText = page.get_text("text").strip()
            if pageText:
                pages.append(pageText)
                continue

            pix = page.get_pixmap(dpi=300)
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tempFile:
                tempFile.write(pix.tobytes("png"))
                tempPath = tempFile.name

            try:
                pageText = self.extractText(tempPath)
            finally:
                if os.path.exists(tempPath):
                    os.remove(tempPath)

            if pageText:
                pages.append(pageText)

        return "\n\n".join(pages)


class LLMJSONFormatter:
    """Converts OCR text into a structured JSON payload using an LLM when available."""

    def __init__(self, client: Any = None, model: str = "gpt-4o-mini"):
        self.client = client
        self.model = model

    def format(self, sourceName: str, text: str) -> dict[str, Any]:
        if not text:
            raise ValueError("OCR text is empty")

        if self.client is None:
            raise ValueError("OpenAI client is required")

        prompt = (
            "Convert the following OCR text into a clean JSON object with fields: "
            "source, title, summary, sections, entities. "
            "Return only valid JSON.\n\n"
            f"Source file: {sourceName}\n\nOCR text:\n{text[:12000]}"
        )

        response = self.client.responses.create(
            model=self.model,
            input=prompt,
        )
        content = response.output_text if hasattr(response, "output_text") else str(response)
        return self.parseJson(content)

    def parseJson(self, content: str) -> dict[str, Any]:
        cleaned = content.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, re.S)
            if match:
                return json.loads(match.group(0))
            raise ValueError("LLM response was not valid JSON")


class OCRToJSONPipeline:
    """End-to-end OCR extraction and structuring pipeline for PDF or image files."""

    def __init__(self, extractor: PaddleOCRExtractor | None = None, formatter: LLMJSONFormatter | None = None):
        self.extractor = extractor or PaddleOCRExtractor()
        self.formatter = formatter

    def run(self, filePath: str, client: Any = None, model: str = "gpt-4o-mini") -> dict[str, Any]:
        if self.formatter is None:
            self.formatter = LLMJSONFormatter(client=client, model=model)

        if filePath.lower().endswith(".pdf"):
            text = self.extractor.extractFromPdf(filePath)
        else:
            text = self.extractor.extractText(filePath)
        return self.formatter.format(filePath, text)
