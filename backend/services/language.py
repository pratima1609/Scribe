import re
from typing import Optional

from langdetect import DetectorFactory, detect

# Ensure deterministic predictions
DetectorFactory.seed = 0


def _contains_devanagari(text: str) -> bool:
    return bool(re.search("[\u0900-\u097F]", text))


def detect_language(text: str) -> str:
    """Detect language and normalize to 'en' or 'hi'. Defaults to English."""
    if not text or not text.strip():
        return "en"

    cleaned = text.strip()

    # Quick heuristic for Hindi scripts
    if _contains_devanagari(cleaned):
        return "hi"

    try:
        code = detect(cleaned)
    except Exception:
        return "en"

    if code.startswith("hi"):
        return "hi"
    return "en"
