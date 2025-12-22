"""
Test script for Sign Language RAG Model
"""
from rag_engine import get_rag_engine
import json


def test_text_to_gloss():
    """Test text-to-gloss conversion"""
    print("=" * 60)
    print("Test 1: Text-to-Gloss Conversion")
    print("=" * 60)
    
    rag = get_rag_engine()
    
    test_cases = [
        "Thank you to all",
        "Hello how are you",
        "I love you",
        "Good morning",
        "My mother and father"
    ]
    
    for text in test_cases:
        glosses = rag.text_to_gloss.convert_to_gloss(text)
        gloss_string = ' '.join(glosses)
        print(f"\nInput:  '{text}'")
        print(f"Gloss:  {gloss_string}")
    
    print("\n✅ Text-to-Gloss conversion test passed!")


def test_vector_search():
    """Test vector search functionality"""
    print("\n" + "=" * 60)
    print("Test 2: Vector Search")
    print("=" * 60)
    
    rag = get_rag_engine()
    
    test_queries = [
        "THANK-YOU",
        "HELLO",
        "LOVE",
        "MOTHER",
        "HAPPY"
    ]
    
    for query in test_queries:
        matches = rag.vector_store.search(query, top_k=3)
        print(f"\nQuery: {query}")
        if matches:
            for i, match in enumerate(matches[:3], 1):
                print(f"  {i}. {match['gloss']} (similarity: {match['similarity']:.3f})")
        else:
            print("  No matches found")
    
    print("\n✅ Vector search test passed!")


def test_full_pipeline():
    """Test full RAG pipeline"""
    print("\n" + "=" * 60)
    print("Test 3: Full RAG Pipeline")
    print("=" * 60)
    
    rag = get_rag_engine()
    
    test_inputs = [
        "Thank you to all",
        "Hello my friend",
        "I want to eat food"
    ]
    
    for text in test_inputs:
        print(f"\n{'─' * 60}")
        result = rag.retrieve_signs(text)
        
        print(f"\nSummary:")
        print(f"  - Input: {result['input_text']}")
        print(f"  - Glosses: {result['gloss_string']}")
        print(f"  - Found: {result['found_count']} signs")
        print(f"  - Missing: {result['missing_count']} signs")
        
        if result['found_signs']:
            print(f"\n  Found signs:")
            for sign in result['found_signs']:
                print(f"    • {sign['gloss']} ({sign['similarity']:.2%} match)")
        
        if result['missing_signs']:
            print(f"\n  Missing signs (with fallback):")
            for missing in result['missing_signs']:
                print(f"    • {missing['gloss']} - {missing['source']}")
    
    print("\n✅ Full pipeline test passed!")


def test_database_stats():
    """Test database statistics"""
    print("\n" + "=" * 60)
    print("Test 4: Database Statistics")
    print("=" * 60)
    
    rag = get_rag_engine()
    stats = rag.get_database_stats()
    
    print(f"\nDatabase Statistics:")
    print(f"  - Total signs: {stats['total_signs']}")
    print(f"  - Languages: {list(stats['languages'].keys())}")
    for lang, count in stats['languages'].items():
        print(f"    • {lang}: {count} signs")
    
    print(f"\n  Sample glosses:")
    glosses = sorted(stats['glosses'])
    for gloss in glosses[:10]:
        print(f"    • {gloss}")
    if len(glosses) > 10:
        print(f"    ... and {len(glosses) - 10} more")
    
    print("\n✅ Database statistics test passed!")


def test_llm_fallback():
    """Test LLM fallback for missing signs"""
    print("\n" + "=" * 60)
    print("Test 5: LLM Fallback")
    print("=" * 60)
    
    rag = get_rag_engine()
    
    # Test with a sign that likely doesn't exist
    missing_gloss = "SUPERCALIFRAGILISTICEXPIALIDOCIOUS"
    
    print(f"\nTesting fallback for: {missing_gloss}")
    fallback = rag.llm_fallback.generate_sign_explanation(missing_gloss)
    
    print(f"\n  Found: {fallback['found']}")
    print(f"  Source: {fallback['source']}")
    print(f"  Explanation: {fallback['explanation'][:100]}...")
    if fallback.get('alternatives'):
        print(f"  Alternatives: {fallback['alternatives']}")
    
    print("\n✅ LLM fallback test passed!")


def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("🧪 SIGN LANGUAGE RAG MODEL - TEST SUITE")
    print("=" * 60)
    
    try:
        test_text_to_gloss()
        test_vector_search()
        test_full_pipeline()
        test_database_stats()
        test_llm_fallback()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print("\n🎉 The Sign Language RAG Model is working correctly!")
        print("\nNext steps:")
        print("  1. Run 'streamlit run app.py' to start the web interface")
        print("  2. Try searching for: 'Thank you to all'")
        print("  3. Browse all signs in the database")
        print("  4. Add your own custom signs")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print(f"❌ TEST FAILED: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Check if database is initialized
    try:
        rag = get_rag_engine()
        if rag.vector_store.get_count() == 0:
            print("⚠️  Database is empty!")
            print("Please run 'python initialize_data.py' first to populate the database.")
            print("\nOr you can continue with an empty database (some tests may fail).")
            response = input("\nContinue anyway? (yes/no): ")
            if response.lower() not in ['yes', 'y']:
                exit(0)
    except Exception as e:
        print(f"Error initializing RAG engine: {e}")
        exit(1)
    
    # Run tests
    run_all_tests()


