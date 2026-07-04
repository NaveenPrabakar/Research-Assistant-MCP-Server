import os
import json
from abc import ABC, abstractmethod

import fitz
import pytesseract
from PIL import Image


class DocumentLoader(ABC):
    """Anything that turns a source path into a list of dicts with a 'text' key."""

    @abstractmethod
    def load(self, sourcePath: str) -> list[dict]:
        ...


class PDFLoader(DocumentLoader):
    """Extracts text per page from a PDF, OCR-ing pages with no text layer."""

    def __init__(self, ocrDpi: int = 300):
        self.ocrDpi = ocrDpi

    def load(self, sourcePath: str) -> list[dict]:
        doc = fitz.open(sourcePath)
        pages = []
        for i in range(doc.page_count):
            page = doc.load_page(i)
            text = page.get_text("text").strip()
            if not text:
                text = self.ocrPage(page)
            pages.append({"pageNumber": i + 1, "text": text})
        return pages

    def ocrPage(self, page) -> str:
        pix = page.get_pixmap(dpi=self.ocrDpi)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        return pytesseract.image_to_string(img).strip()


class JSONFolderLoader(DocumentLoader):
    """Reads every .json file in a folder into a {'source', 'text'} dict."""

    def load(self, sourcePath: str) -> list[dict]:
        docs = []
        for filename in os.listdir(sourcePath):
            if filename.endswith(".json"):
                with open(os.path.join(sourcePath, filename)) as f:
                    data = json.load(f)
                docs.append({"source": filename, "text": json.dumps(data, indent=2)})
        return docs