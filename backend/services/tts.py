import tempfile
from io import BytesIO
from typing import Optional

import pyttsx3


class TTSService:
    """Lightweight TTS using pyttsx3 (Windows SAPI voices)."""

    def __init__(self):
        self.engine = pyttsx3.init()
        self.voice_en = self._find_voice(prefer_lang="en")
        self.voice_hi = self._find_voice(prefer_lang="hi")

    def _find_voice(self, prefer_lang: str) -> Optional[str]:
        voices = self.engine.getProperty("voices")
        for v in voices:
            lang = ",".join(v.languages) if isinstance(v.languages, (list, tuple)) else str(v.languages)
            desc = f"{v.id} {v.name} {lang}".lower()
            if prefer_lang.lower() in desc:
                return v.id
        return None

    def synthesize(self, text: str, lang: str = "en") -> bytes:
        if not text or not text.strip():
            raise ValueError("Text is required for TTS")

        voice_id = self.voice_hi if lang == "hi" else self.voice_en
        if voice_id:
            self.engine.setProperty("voice", voice_id)
        self.engine.setProperty("rate", 165)

        with tempfile.NamedTemporaryFile(delete=True, suffix=".wav") as tmp:
            self.engine.save_to_file(text, tmp.name)
            self.engine.runAndWait()
            tmp.seek(0)
            audio_bytes = tmp.read()

        if not audio_bytes:
            raise RuntimeError("TTS synthesis produced no audio")

        return audio_bytes


tts_service = TTSService()
