import os
from typing import Optional

import httpx


class LibreTranslateClient:
    """Thin client for a local LibreTranslate instance."""

    def __init__(self, base_url: Optional[str] = None, timeout: int = 10):
        self.base_url = (base_url or os.getenv("LIBRETRANSLATE_URL") or "http://localhost:5000").rstrip("/")
        self.timeout = timeout

    def translate(self, text: str, source: str, target: str) -> Optional[str]:
        if not text or not text.strip():
            return ""

        url = f"{self.base_url}/translate"
        payload = {
            "q": text,
            "source": source,
            "target": target,
            "format": "text",
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, data=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("translatedText") or ""
        except Exception:
            return None
