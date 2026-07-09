import tempfile
import unittest
from pathlib import Path
from unittest import mock

from Video_Model.transcription import VideoTranscriptService


class DummyRenderer:
    def __init__(self):
        self.report = None

    def render(self, report):
        self.report = report
        return {"report": report}


class DummyWriter:
    def __init__(self):
        self.document = None
        self.output = None

    def write(self, document, output):
        self.document = document
        self.output = Path(output)
        self.output.parent.mkdir(parents=True, exist_ok=True)
        self.output.write_text("dummy-pdf")
        return self.output


class VideoTranscriptServiceTests(unittest.TestCase):
    def test_transcribe_to_pdf_builds_report_and_writes_output(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            source_audio = Path(tmp_dir) / "clip.wav"
            source_audio.write_bytes(b"fake audio")
            output_pdf = Path(tmp_dir) / "out" / "transcript.pdf"

            renderer = DummyRenderer()
            writer = DummyWriter()

            service = VideoTranscriptService(
                transcriber=lambda audio_path: "Transcript text",
                renderer=renderer,
                writer=writer,
            )

            result = service.transcribe_to_pdf(source_audio, output_pdf, title="Demo")

            self.assertEqual(result, output_pdf)
            self.assertTrue(output_pdf.exists())
            self.assertEqual(renderer.report.title, "Demo")
            self.assertEqual(renderer.report.notes[0].content, "Transcript text")
            self.assertEqual(writer.output, output_pdf)

    def test_transcribe_audio_uses_openai_whisper_api(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            audio_path = Path(tmp_dir) / "audio.wav"
            audio_path.write_bytes(b"audio")

            service = VideoTranscriptService(
                renderer=DummyRenderer(),
                writer=DummyWriter(),
            )

            with mock.patch("Video_Model.transcription.OpenAI") as openai_cls:
                mock_client = mock.Mock()
                mock_client.audio.transcriptions.create.return_value = mock.Mock(text="Api transcript")
                openai_cls.return_value = mock_client

                transcript = service._transcribe_audio(audio_path)

            self.assertEqual(transcript, "Api transcript")
            mock_client.audio.transcriptions.create.assert_called_once()
            kwargs = mock_client.audio.transcriptions.create.call_args.kwargs
            self.assertEqual(kwargs["model"], "whisper-1")
            self.assertEqual(kwargs["file"], audio_path)


if __name__ == "__main__":
    unittest.main()
