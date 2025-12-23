import os
from typing import Optional

import httpx

# Import Google Translate client for Hindi translations
from services.google_translate import get_google_translate_client, GoogleTranslateClient


# =============================================================================
# GOOGLE TRANSLATE CLIENT (Active for Hindi translations)
# =============================================================================

class TranslationClient:
    """
    Translation client that uses Google Translate API.
    This is the active implementation for Hindi <-> English translations.
    """

    def __init__(self):
        self._google_client = get_google_translate_client()

    def translate(self, text: str, source: str, target: str) -> Optional[str]:
        """
        Translate text using Google Translate API.
        
        Args:
            text: Text to translate
            source: Source language code ('hi' or 'en')
            target: Target language code ('hi' or 'en')
            
        Returns:
            Translated text or None on error
        """
        return self._google_client.translate(text, source, target)

    def detect_language(self, text: str) -> Optional[str]:
        """Detect language using Google Translate API."""
        return self._google_client.detect_language(text)


# =============================================================================
# LIBRETRANSLATE CLIENT (Commented out - kept for reference)
# =============================================================================

# class LibreTranslateClient:
#     """Thin client for a local LibreTranslate instance."""
#
#     def __init__(self, base_url: Optional[str] = None, timeout: int = 10):
#         self.base_url = (base_url or os.getenv("LIBRETRANSLATE_URL") or "http://localhost:5000").rstrip("/")
#         self.timeout = timeout
#
#     def translate(self, text: str, source: str, target: str) -> Optional[str]:
#         if not text or not text.strip():
#             return ""
#
#         url = f"{self.base_url}/translate"
#         payload = {
#             "q": text,
#             "source": source,
#             "target": target,
#             "format": "text",
#         }
#
#         try:
#             with httpx.Client(timeout=self.timeout) as client:
#                 response = client.post(url, data=payload)
#                 response.raise_for_status()
#                 data = response.json()
#                 return data.get("translatedText") or ""
#         except Exception:
#             return None


# Alias for backward compatibility - points to new Google Translate based client
LibreTranslateClient = TranslationClient
