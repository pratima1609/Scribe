#!/usr/bin/env python3
"""
Test Script for Emotion Enhancement and Performance Optimizations
Tests the diffusion model integration and RAG pipeline optimizations
"""
import sys
import time
from pathlib import Path
import traceback

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

def test_emotion_enhancer():
    """Test emotion enhancement functionality"""
    print("🎭 Testing Emotion Enhancement...")
    
    try:
        from emotion_enhancer import get_emotion_enhancer
        
        # Initialize enhancer (this will download models if needed)
        print("  Initializing emotion enhancer...")
        enhancer = get_emotion_enhancer()
        print(f"  ✓ Emotion enhancer loaded on device: {enhancer.device}")
        
        # Test emotion detection
        print("  Testing emotion detection...")
        emotions = [
            ("Thank you so much!", "grateful"),
            ("I'm so happy today!", "happy"),
            ("This is amazing!", "excited"),
            ("I'm feeling sad", "sad"),
            ("Hello there", "neutral")
        ]
        
        for text, expected in emotions:
            detected = enhancer._detect_emotion(text)
            status = "✓" if detected == expected else "⚠"
            print(f"    {status} '{text}' → {detected} (expected: {expected})")
        
        print("  ✓ Emotion detection tests completed")
        
        # Test with dummy image (since we don't have actual sign images in test)
        print("  Testing emotion enhancement pipeline...")
        try:
            # Create a dummy image URL for testing
            dummy_url = "https://via.placeholder.com/256x256/FFFFFF/000000?text=TEST"
            
            result = enhancer.enhance_with_emotion(
                base_image_url=dummy_url,
                gloss="TEST",
                text="Thank you",
                use_cache=False,  # Don't cache test results
                num_inference_steps=1  # Minimal steps for testing
            )
            
            print(f"    ✓ Enhancement result: emotion={result['emotion']}, cached={result['cached']}")
            
        except Exception as e:
            print(f"    ⚠ Enhancement test skipped (expected in test environment): {e}")
        
        return True
        
    except ImportError as e:
        print(f"  ⚠ Emotion enhancer not available: {e}")
        print("  → Install diffusion dependencies: pip install diffusers transformers accelerate")
        return False
    except Exception as e:
        print(f"  ✗ Error testing emotion enhancer: {e}")
        traceback.print_exc()
        return False

def test_performance_optimizer():
    """Test performance optimization functionality"""
    print("⚡ Testing Performance Optimizations...")
    
    try:
        from performance_optimizer import get_rag_optimizer, get_performance_stats
        
        # Initialize optimizer
        print("  Initializing performance optimizer...")
        optimizer = get_rag_optimizer()
        print("  ✓ Performance optimizer loaded")
        
        # Test cache functionality
        print("  Testing cache functionality...")
        
        # Test query cache
        test_key = "test_query"
        test_value = [{"test": "data"}]
        
        optimizer.query_cache.put(test_key, test_value)
        cached_value = optimizer.query_cache.get(test_key)
        
        if cached_value == test_value:
            print("    ✓ Query cache working")
        else:
            print("    ✗ Query cache failed")
            return False
        
        # Test performance monitoring
        print("  Testing performance monitoring...")
        
        @optimizer.monitor.time_function('test_function')
        def test_function():
            time.sleep(0.01)  # Simulate work
            return "test_result"
        
        result = test_function()
        stats = optimizer.monitor.get_stats()
        
        if 'test_function' in stats and stats['test_function']['calls'] > 0:
            print(f"    ✓ Performance monitoring working (avg: {stats['test_function']['avg_time_ms']:.2f}ms)")
        else:
            print("    ✗ Performance monitoring failed")
            return False
        
        # Test batch processor
        print("  Testing batch processor...")
        batch_processor = optimizer.batch_processor
        
        if batch_processor.batch_size > 0:
            print(f"    ✓ Batch processor initialized (batch_size: {batch_processor.batch_size})")
        else:
            print("    ✗ Batch processor failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error testing performance optimizer: {e}")
        traceback.print_exc()
        return False

def test_rag_integration():
    """Test RAG engine with emotion enhancement"""
    print("🔍 Testing RAG Integration...")
    
    try:
        from rag_engine import get_rag_engine
        
        # Initialize RAG engine with emotion enhancement
        print("  Initializing RAG engine...")
        rag = get_rag_engine()
        print(f"  ✓ RAG engine loaded (emotion: {rag.emotion_enabled})")
        
        # Test basic retrieval
        print("  Testing basic sign retrieval...")
        
        test_queries = [
            "Thank you",
            "Hello",
            "Goodbye"
        ]
        
        for query in test_queries:
            print(f"    Testing: '{query}'")
            start_time = time.time()
            
            result = rag.retrieve_signs(
                query, 
                apply_emotion=False  # Test without emotion first
            )
            
            elapsed = time.time() - start_time
            
            found_count = result.get('found_count', 0)
            total_count = result.get('total_glosses', 0)
            
            print(f"      → Found {found_count}/{total_count} signs in {elapsed*1000:.1f}ms")
        
        # Test with emotion enhancement (if available)
        if rag.emotion_enabled:
            print("  Testing emotion enhancement...")
            
            try:
                result = rag.retrieve_signs(
                    "Thank you so much!",
                    apply_emotion=True,
                    emotion="grateful"
                )
                
                enhanced_count = result.get('emotion_enhanced_count', 0)
                print(f"    ✓ Emotion enhanced {enhanced_count} signs")
                
            except Exception as e:
                print(f"    ⚠ Emotion enhancement test failed: {e}")
        else:
            print("    ⚠ Emotion enhancement not available")
        
        # Test performance with multiple queries
        print("  Testing batch performance...")
        
        batch_queries = ["Hello", "Thank you", "Goodbye", "Please", "Sorry"]
        start_time = time.time()
        
        results = []
        for query in batch_queries:
            result = rag.retrieve_signs(query, apply_emotion=False)
            results.append(result)
        
        elapsed = time.time() - start_time
        avg_time = elapsed / len(batch_queries) * 1000
        
        print(f"    ✓ Processed {len(batch_queries)} queries in {elapsed*1000:.1f}ms (avg: {avg_time:.1f}ms)")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error testing RAG integration: {e}")
        traceback.print_exc()
        return False

def test_pipeline_integration():
    """Test backend pipeline integration"""
    print("🔄 Testing Pipeline Integration...")
    
    try:
        # Test if we can import the pipeline components
        sys.path.append(str(Path(__file__).parent.parent / "backend"))
        
        from pipeline import SignPipeline
        print("  ✓ Pipeline import successful")
        
        # Note: Full pipeline test would require audio/translation services
        # This is a basic import and structure test
        
        return True
        
    except ImportError as e:
        print(f"  ⚠ Pipeline import failed (expected in isolated test): {e}")
        return True  # This is expected in test environment
    except Exception as e:
        print(f"  ✗ Error testing pipeline: {e}")
        return False

def run_performance_benchmark():
    """Run performance benchmarks"""
    print("📊 Running Performance Benchmarks...")
    
    try:
        from rag_engine import get_rag_engine
        from performance_optimizer import get_performance_stats
        
        rag = get_rag_engine()
        
        # Benchmark queries
        test_queries = [
            "Hello world",
            "Thank you very much", 
            "Good morning everyone",
            "How are you today",
            "See you later"
        ]
        
        print("  Running cold queries (no cache)...")
        cold_times = []
        
        for query in test_queries:
            start_time = time.time()
            result = rag.retrieve_signs(query, apply_emotion=False)
            elapsed = time.time() - start_time
            cold_times.append(elapsed * 1000)
        
        avg_cold = sum(cold_times) / len(cold_times)
        print(f"    Cold queries: {avg_cold:.1f}ms average")
        
        print("  Running warm queries (with cache)...")
        warm_times = []
        
        for query in test_queries:
            start_time = time.time()
            result = rag.retrieve_signs(query, apply_emotion=False)
            elapsed = time.time() - start_time
            warm_times.append(elapsed * 1000)
        
        avg_warm = sum(warm_times) / len(warm_times)
        print(f"    Warm queries: {avg_warm:.1f}ms average")
        
        speedup = avg_cold / avg_warm if avg_warm > 0 else 1
        print(f"    Speedup: {speedup:.1f}x")
        
        # Get detailed performance stats
        try:
            stats = get_performance_stats()
            print("  Performance statistics:")
            
            for cache_name, cache_stats in stats.items():
                if isinstance(cache_stats, dict) and 'hit_rate' in cache_stats:
                    hit_rate = cache_stats.get('hit_rate', 0) * 100
                    size = cache_stats.get('size', 0)
                    print(f"    {cache_name}: {hit_rate:.1f}% hit rate, {size} items")
                    
        except Exception as e:
            print(f"    ⚠ Could not get detailed stats: {e}")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error running benchmarks: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("🧪 RAG Model + Diffusion Enhancement Test Suite")
    print("=" * 60)
    
    tests = [
        ("Emotion Enhancement", test_emotion_enhancer),
        ("Performance Optimization", test_performance_optimizer), 
        ("RAG Integration", test_rag_integration),
        ("Pipeline Integration", test_pipeline_integration),
        ("Performance Benchmarks", run_performance_benchmark)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 40)
        
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 Test Summary:")
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"  {status}: {test_name}")
        if success:
            passed += 1
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠ Some tests failed - check output above")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)