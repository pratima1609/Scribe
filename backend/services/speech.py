from pathlib import Path
import tempfile
from typing import Optional

from fastapi import UploadFile
import whisper


class WhisperTranscriber:
    """Lightweight wrapper around Whisper for local speech-to-text."""

    def __init__(self, model_name: str = "base"):
        self.model_name = model_name
        self._model = None

    def _get_model(self):
        if self._model is None:
            # Load model lazily to keep startup fast
            self._model = whisper.load_model(self.model_name)
        return self._model

    def transcribe(self, audio_file: UploadFile) -> dict:
        """Transcribe an UploadFile-like object to text."""
        suffix = Path(audio_file.filename or "audio.wav").suffix or ".wav"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            contents = audio_file.file.read()
            if not contents or len(contents) < 8000:
                Path(tmp.name).unlink(missing_ok=True)
                raise ValueError("Audio too short to transcribe; please speak for at least 2 seconds")
            tmp.write(contents)
            temp_path = tmp.name

        try:
            result = self._get_model().transcribe(temp_path)
            text = (result.get("text") or "").strip()
            return {
                "text": text,
                "detected_language": result.get("language") or None,
            }
        finally:
            Path(temp_path).unlink(missing_ok=True)
