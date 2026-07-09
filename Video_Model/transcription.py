from __future__ import annotations

import os
from pathlib import Path
from typing import Callable

from Report_tool.models import Note, Report

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None


class VideoTranscriptService:
    def __init__(
        self,
        transcriber: Callable[[Path], str] | None = None,
        renderer=None,
        writer=None,
    ):
        self.transcriber = transcriber or self._transcribe_audio
        self.renderer = renderer
        self.writer = writer

    def transcribe_to_pdf(
        self,
        audio_path: str | Path,
        output_path: str | Path,
        title: str = "Video Transcript",
    ) -> Path:
        audio_path = Path(audio_path)
        output_path = Path(output_path)

        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        output_path.parent.mkdir(parents=True, exist_ok=True)

        transcript = self.transcriber(audio_path)

        report = Report(title=title, notes=[Note(section="Transcript", content=transcript)])
        document = self.renderer.render(report)
        return self.writer.write(document, output_path)

    def _transcribe_audio(self, audio_path: Path) -> str:
        if OpenAI is None:
            raise RuntimeError("openai is required for API transcription.")

        client = OpenAI()
        response = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_path,
        )
        return getattr(response, "text", "").strip()
