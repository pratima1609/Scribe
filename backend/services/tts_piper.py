from pathlib import Path
from typing import Optional

import piper


class PiperTTS:
    """Thin wrapper around Piper for offline TTS."""

    def __init__(
        self,
        en_voice: Path,
        hi_voice: Path,
        length_scale: float = 1.0,
        noise_scale: float = 0.667,
        noise_w: float = 0.8,
    ):
        self.en_voice_path = Path(en_voice)
        self.hi_voice_path = Path(hi_voice)
        self.length_scale = length_scale
        self.noise_scale = noise_scale
        self.noise_w = noise_w

        self.en_voice = self._load_voice(self.en_voice_path)
        self.hi_voice = self._load_voice(self.hi_voice_path)

    def _load_voice(self, path: Path):
        if not path.exists():
            print(f"Warning: Piper voice not found: {path}")
            return None
        try:
            return piper.PiperVoice.load(str(path))
        except Exception as e:
            print(f"Warning: Could not load Piper voice {path}: {e}")
            return None

    def synthesize(self, text: str, lang: str = "en") -> bytes:
        if not text or not text.strip():
            raise ValueError("Text is required for TTS")

        voice = self.hi_voice if lang == "hi" else self.en_voice
        
        if voice is None:
            raise ValueError(f"TTS voice not available for language: {lang}")

        # Some Piper builds return bytes, others yield AudioChunk objects; normalize to bytes
        try:
            result = voice.synthesize(
                text.strip(),
                audio_format="wav",
                length_scale=self.length_scale,
                noise_scale=self.noise_scale,
                noise_w=self.noise_w,
            )
        except TypeError:
            # Fallback: call with only text
            result = voice.synthesize(text.strip())

        if isinstance(result, (bytes, bytearray)):
            audio_bytes = bytes(result)
        else:
            chunks = []
            for chunk in result:
                # Handle multiple possible chunk shapes from different Piper builds
                data = getattr(chunk, "audio", None)

                # Some builds yield (audio_bytes, sample_rate)
                if data is None and isinstance(chunk, (tuple, list)) and chunk:
                    data = chunk[0]

                if data is None:
                    # Last resort: try bytes() and skip if it fails
                    try:
                        data = bytes(chunk)
                    except Exception:
                        continue

                if isinstance(data, memoryview):
                    data = data.tobytes()
                elif hasattr(data, "tobytes"):
                    data = data.tobytes()
                else:
                    data = bytes(data)

                chunks.append(data)

            audio_bytes = b"".join(chunks)

        if not audio_bytes:
            raise RuntimeError("Piper returned empty audio")

        return audio_bytes


class MockTTS:
    """Mock TTS service when Piper is not available"""
    
    def synthesize(self, text: str, lang: str = "en") -> bytes:
        raise ValueError("TTS service not available - Piper voice files not found")


def get_piper_service(en_path: Path, hi_path: Path) -> PiperTTS:
    try:
        return PiperTTS(en_voice=en_path, hi_voice=hi_path)
    except Exception as e:
        print(f"Warning: Could not initialize Piper TTS: {e}")
        print("TTS endpoints will return errors until voice files are provided")
        return MockTTS()
