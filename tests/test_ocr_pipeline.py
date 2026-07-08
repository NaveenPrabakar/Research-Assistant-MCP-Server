import builtins
import importlib
import sys
import unittest
from unittest import mock

from OCR_Model.ocr_pipeline import LLMJSONFormatter


class OCRPipelineTests(unittest.TestCase):
    def test_parse_json_from_markdown_block(self):
        formatter = LLMJSONFormatter(client=None, model="gpt-4o-mini")

        parsed = formatter.parseJson(
            '```json\n{"source": "sample.pdf", "title": "Sample", "summary": "A brief summary"}\n```'
        )

        self.assertEqual(parsed["source"], "sample.pdf")
        self.assertEqual(parsed["title"], "Sample")
        self.assertEqual(parsed["summary"], "A brief summary")

    def test_empty_text_raises_value_error(self):
        formatter = LLMJSONFormatter(client=None, model="gpt-4o-mini")

        with self.assertRaises(ValueError):
            formatter.format("example.pdf", "")

    def test_missing_client_raises_value_error(self):
        formatter = LLMJSONFormatter(client=None, model="gpt-4o-mini")

        with self.assertRaises(ValueError):
            formatter.format("example.pdf", "some text")

    def test_module_import_succeeds_when_paddleocr_import_fails(self):
        originalImport = builtins.__import__

        def flakyImport(name, *args, **kwargs):
            if name == "paddleocr":
                raise OSError("simulated paddleocr load failure")
            return originalImport(name, *args, **kwargs)

        sys.modules.pop("OCR_Model.ocr_pipeline", None)
        with mock.patch("builtins.__import__", side_effect=flakyImport):
            module = importlib.import_module("OCR_Model.ocr_pipeline")

        self.assertTrue(hasattr(module, "PaddleOCRExtractor"))
        self.assertTrue(hasattr(module, "LLMJSONFormatter"))


if __name__ == "__main__":
    unittest.main()
