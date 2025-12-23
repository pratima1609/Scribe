from pathlib import Path
from typing import List, Optional, Dict
import re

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
        # Build a case-insensitive index of available sign assets
        self._sign_index: Dict[str, Path] = {}
        self._build_sign_index()

    def _build_sign_index(self) -> None:
        """Build an index of all sign assets for fast lookup."""
        if not self.signs_dir.exists():
            return
        for file in self.signs_dir.iterdir():
            if file.is_file() and file.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
                # Index by uppercase stem without extension
                key = file.stem.upper()
                self._sign_index[key] = file
                # Also index common variations
                variations = [
                    key.replace("-", " "),
                    key.replace("-", ""),
                    key.replace(" ", "-"),
                    key.replace(" ", ""),
                ]
                for var in variations:
                    if var not in self._sign_index:
                        self._sign_index[var] = file

    def _find_sign_asset(self, gloss: str) -> Optional[Path]:
        """Resolve a gloss token to a local PNG asset in the signs directory."""
        if not gloss:
            return None
            
        normalized = gloss.upper().strip()

        # Comprehensive aliases for common variations
        alias_map = {
            "I": "ME",
            "MY": "ME",
            "MINE": "ME",
            "MYSELF": "ME",
            "GOODBYE": "GOOD-BYE",
            "GOOD BYE": "GOOD-BYE",
            "BYE": "GOOD-BYE",
            "THANK YOU": "THANK-YOU",
            "THANKS": "THANK-YOU",
            "THANKYOU": "THANK-YOU",
            "GOOD MORNING": "GOOD-MORNING",
            "GOODMORNING": "GOOD-MORNING",
            "GOOD NIGHT": "SLEEP",
            "GOODNIGHT": "SLEEP",
            "GOOD AFTERNOON": "AFTERNOON",
            "GOOD EVENING": "EVENING",
            "WAKE UP": "WAKE-UP",
            "WAKEUP": "WAKE-UP",
            "BRUSH TEETH": "BRUSH-TEETH",
            "BRUSHTEETH": "BRUSH-TEETH",
            "COMB HAIR": "COMB-HAIR",
            "COMBHAIR": "COMB-HAIR",
            "MOM": "MOTHER",
            "MAMA": "MOTHER",
            "MUM": "MOTHER",
            "DAD": "FATHER",
            "PAPA": "FATHER",
            "DADDY": "FATHER",
            "GRANDPA": "GRANDFATHER",
            "GRANDMA": "GRANDMOTHER",
            "GRANNY": "GRANDMOTHER",
            "BRO": "BROTHER",
            "SIS": "SISTER",
            "QUICK AND FAST": "QUICK",
            "FAST": "QUICK",
            "FAR & AWAY": "FAR",
            "AWAY": "FAR",
            "SURPRISED": "SUPRISED",  # Handle typo in file name
            "HEAR": "LISTEN",
            "SEE": "WATCH",
            "AFRAID": "SCARED",
            "ILL": "SICK",
            "UNWELL": "SICK",
            "EXHAUSTED": "TIRED",
            "SLEEPY": "TIRED",
            "HOME": "HOUSE",
            "RESTROOM": "BATHROOM",
            "TOILET": "BATHROOM",
            "WASHROOM": "BATHROOM",
        }

        # Apply alias mapping
        alias = alias_map.get(normalized, normalized)

        # Generate search candidates
        candidates = [
            alias,
            alias.replace(" ", "-"),
            alias.replace("_", "-"),
            alias.replace("-", ""),
            alias.replace("-", " "),
            normalized,
            normalized.replace(" ", "-"),
            normalized.replace("_", "-"),
        ]

        # Check our pre-built index first (fast path)
        for candidate in candidates:
            if candidate in self._sign_index:
                return self._sign_index[candidate]

        # Direct file system check as fallback
        for candidate in candidates:
            for ext in [".png", ".PNG", ".jpg", ".JPG", ".jpeg", ".gif", ".webp"]:
                candidate_file = self.signs_dir / f"{candidate}{ext}"
                if candidate_file.exists():
                    return candidate_file
                    
        return None

    def _translate_for_gloss(self, text: str, language: str) -> str:
        """Translate Hindi input to English for gloss conversion when needed."""
        if language != "hi":
            return text
        translated = self.translator.translate(text, source="hi", target="en")
        return translated or text

    def _translate_caption(self, text: str, source_language: str, target_language: str) -> Optional[str]:
        """Translate caption from source to target language."""
        if source_language == target_language:
            return text
        translated = self.translator.translate(text, source=source_language, target=target_language)
        return translated or None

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

        # For Hindi input: translate to English for gloss conversion
        # For English input: use directly
        if detected_language == "hi":
            english_text = self._translate_for_gloss(working_text, detected_language)
            hindi_text = working_text
        else:
            english_text = working_text
            hindi_text = self._translate_caption(working_text, "en", "hi")
        
        # Convert ENGLISH text to gloss tokens (ISL uses English-based glosses)
        gloss_tokens: List[str] = self.converter.convert_to_gloss(english_text) or []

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
            matched_gloss = gloss

            # First try direct local asset match
            asset_path = self._find_sign_asset(gloss)
            if asset_path:
                image_url = f"/signs/{asset_path.name}"
                exists = True
                source = "direct"
            elif match and match.get("similarity", 0) >= 0.5:
                # Use RAG match if similarity is decent
                rag_gloss = match.get("gloss", "")
                matched_asset = self._find_sign_asset(rag_gloss)
                if matched_asset:
                    image_url = f"/signs/{matched_asset.name}"
                    exists = True
                    source = "rag-local"
                    matched_gloss = rag_gloss
                else:
                    # Check if RAG has an illustration URL we can use
                    rag_url = match.get("illustration_url", "")
                    if rag_url:
                        # If it's a local path, try to resolve it
                        if rag_url.startswith("/signs/") or rag_url.startswith("signs/"):
                            image_url = rag_url if rag_url.startswith("/") else f"/{rag_url}"
                            exists = True
                            source = "rag-path"
                        else:
                            image_url = rag_url
                            exists = True
                            source = "rag-url"
                        matched_gloss = rag_gloss
                similarity = match.get("similarity")
            
            # If still not found, try a fuzzy lookup with common variations
            if not exists:
                fuzzy_asset = self._fuzzy_find_asset(gloss)
                if fuzzy_asset:
                    image_url = f"/signs/{fuzzy_asset.name}"
                    exists = True
                    source = "fuzzy"

            signs_payload.append({
                "gloss": gloss,
                "matched_gloss": matched_gloss if matched_gloss != gloss else None,
                "image_url": image_url,
                "exists": exists,
                "source": source,
                "similarity": similarity,
            })

        # Build comprehensive caption object
        captions = {
            "original": working_text,  # What was spoken/typed (in detected language)
            "english": english_text,   # English version (for gloss matching)
            "hindi": hindi_text,       # Hindi version
            "translated": hindi_text if detected_language == "en" else english_text,  # Opposite language
        }

        return {
            "captions": captions,
            "gloss": gloss_tokens,
            "gloss_source": english_text,  # The English text used for gloss generation
            "signs": signs_payload,
            "detected_language": detected_language,
        }
    
    def _fuzzy_find_asset(self, gloss: str) -> Optional[Path]:
        """Attempt fuzzy matching for signs when exact match fails."""
        if not gloss:
            return None
            
        normalized = gloss.upper().strip()
        
        # Try removing common suffixes
        for suffix in ["ING", "ED", "S", "ES", "LY", "ER", "EST"]:
            if normalized.endswith(suffix) and len(normalized) > len(suffix) + 2:
                base = normalized[:-len(suffix)]
                result = self._find_sign_asset(base)
                if result:
                    return result
        
        # Try common word associations (semantic similarity)
        semantic_fallbacks = {
            "CRYING": "SAD", "CRY": "SAD",
            "LAUGHING": "HAPPY", "LAUGH": "HAPPY", "SMILE": "HAPPY", "SMILING": "HAPPY",
            "RUNNING": "RUN", "RAN": "RUN",
            "WALKING": "WALK", "WALKED": "WALK",
            "EATING": "EAT", "ATE": "EAT",
            "SLEEPING": "SLEEP", "SLEPT": "SLEEP",
            "SPEAKING": "MOUTH", "SPEAK": "MOUTH", "TALK": "MOUTH", "TALKING": "MOUTH", "SAY": "MOUTH",
            "LOOKING": "EYES", "LOOK": "EYES",
            "HEARING": "EARS", "HEAR": "EARS",
            "TOUCHING": "HAND", "TOUCH": "HAND",
            "POINTING": "FINGERS", "POINT": "FINGERS",
            "NODDING": "HEAD", "NOD": "HEAD",
            "VEHICLE": "CAR", "VEHICLES": "CAR",
            "PLANE": "AIRPLANE", "AEROPLANE": "AIRPLANE", "JET": "AIRPLANE",
            "SHIP": "BOAT", "SHIPS": "BOAT", "VESSEL": "BOAT",
            "PHYSICIAN": "DOCTOR", "DR": "DOCTOR", "MEDIC": "DOCTOR",
            "COP": "POLICE", "OFFICER": "POLICE", "POLICEMAN": "POLICE",
            "INSTRUCTOR": "TEACHER", "PROFESSOR": "TEACHER", "TUTOR": "TEACHER",
            "PUPIL": "STUDENT", "LEARNER": "STUDENT",
        }
        
        if normalized in semantic_fallbacks:
            return self._find_sign_asset(semantic_fallbacks[normalized])
        
        return None
