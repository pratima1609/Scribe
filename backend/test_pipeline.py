"""Quick test of the pipeline with Hindi/English input."""
import sys
from pathlib import Path

# Add rag-model to path
sys.path.insert(0, str(Path(__file__).parent.parent / "rag-model"))

from pipeline import SignPipeline
from services.speech import WhisperTranscriber
from services.translation import LibreTranslateClient
from rag_engine import get_rag_engine
from text_to_gloss import get_text_to_gloss_converter

def test_pipeline():
    print("Initializing pipeline...")
    pipeline = SignPipeline(
        rag_engine=get_rag_engine(),
        converter=get_text_to_gloss_converter(),
        transcriber=WhisperTranscriber(),
        translator=LibreTranslateClient(),
        signs_dir=Path(__file__).parent.parent / "ISL word signs",
    )
    
    test_cases = [
        ("Hello, I want to go home", "English"),
        ("नमस्ते मैं घर जाना चाहता हूं", "Hindi"),
        ("मेरा नाम जॉन है", "Hindi"),
        ("Good morning, how are you?", "English"),
    ]
    
    print("\n" + "=" * 60)
    print("Pipeline Test Results")
    print("=" * 60)
    
    for text, expected_lang in test_cases:
        print(f"\nInput ({expected_lang}): {text}")
        try:
            result = pipeline.process(None, text)
            print(f"  Detected Language: {result.get('detected_language')}")
            print(f"  Captions: {result.get('captions')}")
            print(f"  Gloss: {result.get('gloss')}")
            print(f"  Signs found: {sum(1 for s in result.get('signs', []) if s.get('exists'))}/{len(result.get('signs', []))}")
        except Exception as e:
            print(f"  Error: {e}")

if __name__ == "__main__":
    test_pipeline()
