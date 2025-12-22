from pathlib import Path
from typing import List, Optional

from fastapi import UploadFile

from services.language import detect_language
from services.speech import WhisperTranscriber
from services.translation import LibreTranslateClient


class SignPipeline:
    """Orchestrates speech→text→gloss→RAG→sign mapping."""

    def __init__(
        self,
        rag_engine,
        converter,
        transcriber: WhisperTranscriber,
        translator: LibreTranslateClient,
        signs_dir: Path,
        search_language: Optional[str] = None,
    ):
        self.rag_engine = rag_engine
        self.converter = converter
        self.transcriber = transcriber
        self.translator = translator
        self.signs_dir = signs_dir
        self.search_language = search_language

    def _find_sign_asset(self, gloss: str) -> Optional[Path]:
        """Resolve a gloss token to a local PNG asset in the signs directory."""
        normalized = gloss.upper()

        # Common aliases to match available PNG filenames
        alias_map = {
            "I": "ME",
            "ME": "ME",
            "MY": "ME",
            "MINE": "ME",
            "GOODBYE": "GOOD-BYE",
            "GOOD BYE": "GOOD-BYE",
            "THANK YOU": "THANK-YOU",
            "GOOD MORNING": "GOOD-MORNING",
            "GOOD NIGHT": "GOOD-NIGHT",
            "GOOD AFTERNOON": "GOOD-AFTERNOON",
            "GOOD EVENING": "GOOD-EVENING",
        }

        alias = alias_map.get(normalized, normalized)

        candidates = [
            alias,
            alias.replace(" ", "-"),
            alias.replace("_", "-"),
        ]

        for candidate in candidates:
            candidate_file = self.signs_dir / f"{candidate}.png"
            if candidate_file.exists():
                return candidate_file
        return None

    def _translate_for_gloss(self, text: str, language: str) -> str:
        """Translate Hindi input to English for gloss conversion when needed."""
        if language != "hi":
            return text
        translated = self.translator.translate(text, source="hi", target="en")
        return translated or text

    def _translate_caption(self, text: str, language: str) -> str:
        """Translate caption to the opposite language for bilingual output."""
        target = "hi" if language == "en" else "en"
        translated = self.translator.translate(text, source=language, target=target)
        return translated or text

    def process(self, audio_file: Optional[UploadFile], text: Optional[str]) -> dict:
        if not audio_file and (not text or not text.strip()):
            raise ValueError("Either audio or text must be provided")

        working_text = (text or "").strip()
        whisper_language = None

        if not working_text and audio_file:
            stt_result = self.transcriber.transcribe(audio_file)
            working_text = stt_result.get("text", "").strip()
            whisper_language = stt_result.get("detected_language")

        if not working_text:
            raise ValueError("No speech content detected")

        # Normalize language detection to en/hi only
        detected_language = whisper_language if whisper_language in {"en", "hi"} else detect_language(working_text)
        detected_language = "hi" if detected_language == "hi" else "en"

        # Convert text to gloss tokens (translate Hindi to English for mapping)
        gloss_input_text = self._translate_for_gloss(working_text, detected_language)
        gloss_tokens: List[str] = self.converter.convert_to_gloss(gloss_input_text) or []

        # RAG vector search for each gloss (batch for efficiency)
        rag_results = []
        if gloss_tokens:
            rag_results = self.rag_engine.vector_store.batch_search(
                queries=gloss_tokens,
                top_k=1,
                language=self.search_language,
            )

        signs_payload = []
        for idx, gloss in enumerate(gloss_tokens):
            match_list = rag_results[idx] if idx < len(rag_results) else []
            match = match_list[0] if match_list else None
            asset_path = self._find_sign_asset(gloss)

            image_url = None
            exists = False
            source = "local"
            similarity = None

            if asset_path:
                image_url = f"/signs/{asset_path.name}"
                exists = True
            elif match:
                # Prefer a local asset for the matched gloss if available, otherwise use the RAG illustration URL
                matched_asset = self._find_sign_asset(match.get("gloss", ""))
                if matched_asset:
                    image_url = f"/signs/{matched_asset.name}"
                    exists = True
                    source = "rag-local"
                else:
                    image_url = match.get("illustration_url")
                    exists = bool(image_url)
                    source = "rag-match"
                similarity = match.get("similarity")

            signs_payload.append({
                "gloss": gloss,
                "image_url": image_url,
                "exists": exists,
                "source": source,
                "similarity": similarity,
            })

        captions = {
            "original": working_text,
            "translated": self._translate_caption(working_text, detected_language),
        }

        return {
            "captions": captions,
            "gloss": gloss_tokens,
            "signs": signs_payload,
        }
