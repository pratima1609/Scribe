"""
Google Cloud Translation API client for Hindi translations.

This module provides translation services using Google Cloud Translation API.
API Key from index.html: AIzaSyAxwErPruXdizflQ5TagytAhz1hudnlxCM
"""
import os
from typing import Optional

import httpx


# Google Translate API Key (can be overridden via environment variable)
GOOGLE_TRANSLATE_API_KEY = os.getenv(
    "GOOGLE_TRANSLATE_API_KEY", 
    "AIzaSyAxwErPruXdizflQ5TagytAhz1hudnlxCM"
)


class GoogleTranslateClient:
    """Client for Google Cloud Translation API v2."""

    def __init__(self, api_key: Optional[str] = None, timeout: int = 10):
        self.api_key = api_key or GOOGLE_TRANSLATE_API_KEY
        self.base_url = "https://translation.googleapis.com/language/translate/v2"
        self.timeout = timeout

    def translate(self, text: str, source: str, target: str) -> Optional[str]:
        """
        Translate text from source language to target language.
        
        Args:
            text: Text to translate
            source: Source language code (e.g., 'hi', 'en')
            target: Target language code (e.g., 'en', 'hi')
            
        Returns:
            Translated text or None on error
        """
        if not text or not text.strip():
            return ""

        url = f"{self.base_url}?key={self.api_key}"
        payload = {
            "q": text,
            "source": source,
            "target": target,
            "format": "text",
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                
                # Google Translate API response structure:
                # { "data": { "translations": [{ "translatedText": "..." }] } }
                translations = data.get("data", {}).get("translations", [])
                if translations:
                    return translations[0].get("translatedText", "")
                return ""
        except httpx.HTTPStatusError as e:
            print(f"Google Translate API error: {e.response.status_code} - {e.response.text}")
            return None
        except Exception as e:
            print(f"Google Translate error: {e}")
            return None

    def detect_language(self, text: str) -> Optional[str]:
        """
        Detect the language of the given text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Language code (e.g., 'hi', 'en') or None on error
        """
        if not text or not text.strip():
            return None

        url = f"https://translation.googleapis.com/language/translate/v2/detect?key={self.api_key}"
        payload = {"q": text}

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                
                # Response structure:
                # { "data": { "detections": [[{ "language": "hi", "confidence": 0.99 }]] } }
                detections = data.get("data", {}).get("detections", [[]])
                if detections and detections[0]:
                    return detections[0][0].get("language")
                return None
        except Exception as e:
            print(f"Google Translate detect error: {e}")
            return None


# Singleton instance
_google_translate_client: Optional[GoogleTranslateClient] = None


def get_google_translate_client() -> GoogleTranslateClient:
    """Get or create the Google Translate client singleton."""
    global _google_translate_client
    if _google_translate_client is None:
        _google_translate_client = GoogleTranslateClient()
    return _google_translate_client
