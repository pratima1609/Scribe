"""
Test script for validating the refined gloss conversion and sign matching.
"""
import sys
from pathlib import Path

# Add rag-model to path
sys.path.insert(0, str(Path(__file__).parent.parent / "rag-model"))

from text_to_gloss import get_text_to_gloss_converter

def test_gloss_conversion():
    """Test the enhanced text-to-gloss converter."""
    converter = get_text_to_gloss_converter()
    
    test_cases = [
        # Basic greetings
        ("Hello, how are you?", ["HELLO"]),
        ("Good morning!", ["GOOD-MORNING"]),
        ("Thank you very much", ["THANK-YOU"]),
        ("Goodbye", ["GOOD-BYE"]),
        
        # Sentences with available signs
        ("I want to go home", ["ME", "WANT", "GO", "HOUSE"]),
        ("My mother is a teacher", ["ME", "MOTHER", "TEACHER"]),
        ("The doctor helped my father", ["DOCTOR", "HELP", "ME", "FATHER"]),
        
        # Actions
        ("I am eating food", ["ME", "EAT"]),
        ("She is sleeping", ["SLEEP"]),
        ("We are walking to school", ["WE", "WALK", "SCHOOL"]),
        
        # Emotions
        ("I am happy today", ["ME", "HAPPY", "TODAY"]),
        ("He looks tired", ["TIRED"]),
        ("She is scared", ["SCARED"]),
        
        # Complex sentences
        ("My brother and sister go to school", ["ME", "BROTHER", "SISTER", "GO", "SCHOOL"]),
        ("The train is coming tomorrow", ["TRAIN", "COME", "TOMORROW"]),
    ]
    
    print("=" * 60)
    print("Testing Text-to-Gloss Conversion")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for text, expected in test_cases:
        result = converter.convert_to_gloss(text)
        
        # Check if expected glosses are in result
        match = all(g in result for g in expected)
        
        status = "✓ PASS" if match else "✗ FAIL"
        if match:
            passed += 1
        else:
            failed += 1
            
        print(f"\n{status}: '{text}'")
        print(f"  Expected: {expected}")
        print(f"  Got:      {result}")
    
    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)


def test_semantic_alternatives():
    """Test the semantic fallback system."""
    converter = get_text_to_gloss_converter()
    
    test_words = [
        ("crying", "SAD"),
        ("laughing", "HAPPY"),
        ("frightened", "SCARED"),
        ("physician", "DOCTOR"),
        ("automobile", "CAR"),
        ("residence", "HOUSE"),
    ]
    
    print("\n" + "=" * 60)
    print("Testing Semantic Alternatives")
    print("=" * 60)
    
    for word, expected_alt in test_words:
        alt = converter.get_semantic_alternative(word.upper())
        status = "✓" if alt == expected_alt else "✗"
        print(f"{status} '{word}' -> {alt} (expected: {expected_alt})")


def test_coverage_stats():
    """Test the coverage statistics feature."""
    converter = get_text_to_gloss_converter()
    
    test_texts = [
        "Hello, my name is John",
        "I love my mother and father",
        "The physician treated the patient with medicine",
        "We are going to school tomorrow morning",
    ]
    
    print("\n" + "=" * 60)
    print("Testing Coverage Statistics")
    print("=" * 60)
    
    for text in test_texts:
        stats = converter.get_coverage_stats(text)
        print(f"\n'{text}'")
        print(f"  Total glosses: {stats['total_glosses']}")
        print(f"  Directly available: {stats['directly_available']}")
        print(f"  Fallback possible: {stats['fallback_possible']}")
        print(f"  Direct coverage: {stats['coverage_percentage']:.1f}%")
        print(f"  Potential coverage: {stats['potential_coverage']:.1f}%")


def test_available_signs():
    """Check how many signs are available."""
    converter = get_text_to_gloss_converter()
    
    print("\n" + "=" * 60)
    print("Available Signs Summary")
    print("=" * 60)
    print(f"Total available signs: {len(converter.available_signs)}")
    
    # Group by category
    categories = {
        "Emotions": ["HAPPY", "SAD", "ANGRY", "SCARED", "TIRED", "EXCITED", "BORED", "CALM", "CONFUSED", "NERVOUS"],
        "People": ["MOTHER", "FATHER", "BROTHER", "SISTER", "FRIEND", "TEACHER", "STUDENT", "DOCTOR"],
        "Actions": ["GO", "COME", "EAT", "SLEEP", "WALK", "RUN", "WORK", "HELP", "LEARN", "THINK"],
        "Transport": ["CAR", "BUS", "TRAIN", "AIRPLANE", "BICYCLE", "BOAT", "TAXI", "TRUCK"],
    }
    
    for category, signs in categories.items():
        available = [s for s in signs if s in converter.available_signs]
        print(f"\n{category}: {len(available)}/{len(signs)} available")
        print(f"  {', '.join(available)}")


if __name__ == "__main__":
    test_gloss_conversion()
    test_semantic_alternatives()
    test_coverage_stats()
    test_available_signs()
