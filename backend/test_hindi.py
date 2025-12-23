# -*- coding: utf-8 -*-
"""Test Hindi translation flow."""
import requests
import json

def test_libretranslate():
    """Test LibreTranslate directly."""
    url = "http://localhost:5000/translate"
    payload = {
        "q": "नमस्ते मैं घर जाना चाहता हूं",
        "source": "hi",
        "target": "en"
    }
    
    response = requests.post(url, json=payload)
    print(f"LibreTranslate Response: {response.status_code}")
    print(f"Result: {response.json()}")
    return response.json()

def test_pipeline_api():
    """Test the Scribe API with Hindi text."""
    url = "http://localhost:8000/api/translate"
    
    # Test with Hindi text
    files = {"text": (None, "नमस्ते मैं घर जाना चाहता हूं")}
    
    response = requests.post(url, data={"text": "नमस्ते मैं घर जाना चाहता हूं"})
    print(f"\nScribe API Response: {response.status_code}")
    result = response.json()
    print(f"Detected Language: {result.get('detected_language')}")
    print(f"Captions: {json.dumps(result.get('captions', {}), indent=2, ensure_ascii=False)}")
    print(f"Gloss Source: {result.get('gloss_source')}")
    print(f"Gloss Tokens: {result.get('gloss')}")
    print(f"Signs Found: {len([s for s in result.get('signs', []) if s.get('exists')])}/{len(result.get('signs', []))}")

if __name__ == "__main__":
    print("=" * 60)
    print("Testing LibreTranslate...")
    print("=" * 60)
    try:
        test_libretranslate()
    except Exception as e:
        print(f"LibreTranslate Error: {e}")
    
    print("\n" + "=" * 60)
    print("Testing Scribe Pipeline API...")
    print("=" * 60)
    try:
        test_pipeline_api()
    except Exception as e:
        print(f"Scribe API Error: {e}")
