from pathlib import Path
import tempfile
from typing import Optional, Dict, Any
import os

from fastapi import UploadFile
import whisper


class WhisperTranscriber:
    """Enhanced wrapper around Whisper for local speech-to-text with better accuracy."""

    # Supported languages with their Whisper codes
    SUPPORTED_LANGUAGES = {
        "en": "english",
        "hi": "hindi",
        "english": "en",
        "hindi": "hi",
    }

    def __init__(self, model_name: str = "base", language_hint: Optional[str] = None):
        """
        Initialize the Whisper transcriber.
        
        Args:
            model_name: Whisper model size (tiny, base, small, medium, large)
            language_hint: Optional language hint for better detection
        """
        self.model_name = model_name
        self.language_hint = language_hint
        self._model = None

    def _get_model(self):
        if self._model is None:
            # Load model lazily to keep startup fast
            self._model = whisper.load_model(self.model_name)
        return self._model

    def transcribe(
        self, 
        audio_file: UploadFile, 
        language: Optional[str] = None,
        task: str = "transcribe"
    ) -> Dict[str, Any]:
        """
        Transcribe an UploadFile-like object to text with enhanced accuracy.
        
        Args:
            audio_file: The uploaded audio file
            language: Optional language code (en, hi) to force language
            task: Either "transcribe" or "translate" (translate converts to English)
        
        Returns:
            Dictionary with text, detected_language, segments, and confidence
        """
        suffix = Path(audio_file.filename or "audio.wav").suffix or ".wav"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            contents = audio_file.file.read()
            # More lenient minimum audio length check (1 second at typical sample rates)
            min_audio_bytes = 4000  # ~0.5 seconds at 16-bit 8kHz
            if not contents or len(contents) < min_audio_bytes:
                Path(tmp.name).unlink(missing_ok=True)
                raise ValueError("Audio too short to transcribe; please speak for at least 1 second")
            tmp.write(contents)
            temp_path = tmp.name

        try:
            # Build transcription options for better accuracy
            transcribe_options = {
                "task": task,
                "fp16": False,  # Use FP32 for better accuracy on CPU
                "best_of": 3,   # Consider top 3 beam search results
                "beam_size": 5, # Larger beam size for better accuracy
                "patience": 1.0,
                "compression_ratio_threshold": 2.4,
                "logprob_threshold": -1.0,
                "no_speech_threshold": 0.6,
            }
            
            # If language is specified, use it; otherwise let Whisper detect
            effective_language = language or self.language_hint
            if effective_language:
                # Normalize language code
                if effective_language in self.SUPPORTED_LANGUAGES:
                    effective_language = self.SUPPORTED_LANGUAGES.get(effective_language, effective_language)
                    if len(effective_language) > 2:
                        # Convert full name back to code
                        effective_language = {"english": "en", "hindi": "hi"}.get(effective_language, effective_language)
                transcribe_options["language"] = effective_language
            
            result = self._get_model().transcribe(temp_path, **transcribe_options)
            
            text = (result.get("text") or "").strip()
            detected_lang = result.get("language") or None
            
            # Normalize detected language to our standard codes
            if detected_lang and detected_lang not in ("en", "hi"):
                detected_lang = self.SUPPORTED_LANGUAGES.get(detected_lang, detected_lang)
            
            # Extract segments for potential word-level timing
            segments = []
            if "segments" in result:
                for seg in result["segments"]:
                    segments.append({
                        "start": seg.get("start", 0),
                        "end": seg.get("end", 0),
                        "text": seg.get("text", "").strip(),
                        "confidence": 1.0 - seg.get("no_speech_prob", 0),
                    })
            
            # Calculate overall confidence from segments
            avg_confidence = 1.0
            if segments:
                avg_confidence = sum(s["confidence"] for s in segments) / len(segments)
            
            return {
                "text": text,
                "detected_language": detected_lang,
                "segments": segments,
                "confidence": avg_confidence,
            }
        finally:
            Path(temp_path).unlink(missing_ok=True)
    
    def transcribe_with_translation(self, audio_file: UploadFile) -> Dict[str, Any]:
        """
        Transcribe audio and translate to English if needed.
        
        Returns both original transcription and English translation.
        """
        # First transcribe in original language
        original_result = self.transcribe(audio_file)
        
        # Reset file position for potential re-read
        audio_file.file.seek(0)
        
        result = {
            "text": original_result["text"],
            "detected_language": original_result["detected_language"],
            "confidence": original_result["confidence"],
        }
        
        # If not English, also get English translation
        if original_result["detected_language"] != "en":
            audio_file.file.seek(0)
            translation_result = self.transcribe(audio_file, task="translate")
            result["english_translation"] = translation_result["text"]
        else:
            result["english_translation"] = original_result["text"]
        
        return result
