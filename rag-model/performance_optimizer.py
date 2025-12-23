"""
Advanced Performance Optimizations for RAG Pipeline
Implements caching, batch processing, and memory optimizations
"""
import time
import hashlib
import pickle
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from functools import wraps, lru_cache
import threading
from collections import OrderedDict
import config

class PerformanceCache:
    """Thread-safe LRU cache with disk persistence"""
    
    def __init__(self, max_size: int = 1000, cache_file: Optional[Path] = None):
        self.max_size = max_size
        self.cache_file = cache_file
        self.cache: OrderedDict = OrderedDict()
        self.lock = threading.RLock()
        self.hit_count = 0
        self.miss_count = 0
        
        if cache_file and cache_file.exists():
            self._load_from_disk()
    
    def _load_from_disk(self):
        """Load cache from disk"""
        try:
            with open(self.cache_file, 'rb') as f:
                self.cache = pickle.load(f)
            print(f"Loaded {len(self.cache)} items from cache file")
        except Exception as e:
            print(f"Warning: Could not load cache from disk: {e}")
            self.cache = OrderedDict()
    
    def _save_to_disk(self):
        """Save cache to disk"""
        if not self.cache_file:
            return
        try:
            self.cache_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.cache_file, 'wb') as f:
                pickle.dump(self.cache, f)
        except Exception as e:
            print(f"Warning: Could not save cache to disk: {e}")
    
    def get(self, key: str) -> Any:
        """Get item from cache"""
        with self.lock:
            if key in self.cache:
                # Move to end (most recently used)
                value = self.cache.pop(key)
                self.cache[key] = value
                self.hit_count += 1
                return value
            else:
                self.miss_count += 1
                return None
    
    def put(self, key: str, value: Any):
        """Put item in cache"""
        with self.lock:
            if key in self.cache:
                # Update existing
                self.cache.pop(key)
            elif len(self.cache) >= self.max_size:
                # Remove least recently used
                self.cache.popitem(last=False)
            
            self.cache[key] = value
    
    def clear(self):
        """Clear cache"""
        with self.lock:
            self.cache.clear()
            self.hit_count = 0
            self.miss_count = 0
    
    def save(self):
        """Save cache to disk"""
        with self.lock:
            self._save_to_disk()
    
    def stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self.lock:
            total = self.hit_count + self.miss_count
            hit_rate = self.hit_count / total if total > 0 else 0
            return {
                'size': len(self.cache),
                'max_size': self.max_size,
                'hit_count': self.hit_count,
                'miss_count': self.miss_count,
                'hit_rate': hit_rate
            }

class BatchProcessor:
    """Optimized batch processing for RAG operations"""
    
    def __init__(self, batch_size: int = 32):
        self.batch_size = batch_size
    
    def process_embeddings(self, texts: List[str], embedding_generator) -> List:
        """Process embeddings in optimized batches"""
        if not texts:
            return []
        
        # Process in batches
        results = []
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            batch_embeddings = embedding_generator.generate_embeddings(
                batch, 
                batch_size=min(len(batch), self.batch_size)
            )
            results.extend(batch_embeddings)
        
        return results
    
    def process_searches(self, queries: List[str], vector_store, **kwargs) -> List:
        """Process vector searches in optimized batches"""
        if not queries:
            return []
        
        # Use vector store's batch search if available
        if hasattr(vector_store, 'batch_search'):
            return vector_store.batch_search(queries, **kwargs)
        
        # Fallback to sequential processing
        results = []
        for query in queries:
            result = vector_store.search(query, **kwargs)
            results.append(result)
        
        return results

class PerformanceMonitor:
    """Monitor and log performance metrics"""
    
    def __init__(self):
        self.metrics = {}
        self.lock = threading.Lock()
    
    def _record_metric(self, func_name: str, duration: float, success: bool):
        """Record performance metric"""
        with self.lock:
            if func_name not in self.metrics:
                self.metrics[func_name] = {
                    'count': 0,
                    'total_time': 0.0,
                    'min_time': float('inf'),
                    'max_time': 0.0,
                    'success_count': 0,
                    'error_count': 0
                }
            
            metric = self.metrics[func_name]
            metric['count'] += 1
            metric['total_time'] += duration
            metric['min_time'] = min(metric['min_time'], duration)
            metric['max_time'] = max(metric['max_time'], duration)
            
            if success:
                metric['success_count'] += 1
            else:
                metric['error_count'] += 1
    
    def time_function(self, func_name: str):
        """Decorator to time function execution"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    success = True
                except Exception as e:
                    result = e
                    success = False
                finally:
                    end_time = time.time()
                    duration = end_time - start_time
                    self._record_metric(func_name, duration, success)
                
                if not success:
                    raise result
                return result
            return wrapper
        return decorator
    
    def time_context(self, func_name: str):
        """Context manager to time code blocks"""
        return TimingContext(self, func_name)

class TimingContext:
    """Context manager for timing code blocks"""
    
    def __init__(self, monitor, func_name):
        self.monitor = monitor
        self.func_name = func_name
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        end_time = time.time()
        duration = end_time - self.start_time
        success = exc_type is None
        self.monitor._record_metric(self.func_name, duration, success)

class RAGOptimizer:
    """Main optimizer class that coordinates all optimizations"""
    
    def __init__(self):
        # Initialize caches
        cache_dir = Path(config.DATA_DIR) / "performance_cache"
        cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.query_cache = PerformanceCache(
            max_size=1000,
            cache_file=cache_dir / "query_cache.pkl"
        )
        
        self.embedding_cache = PerformanceCache(
            max_size=5000,
            cache_file=cache_dir / "embedding_cache.pkl"
        )
        
        # Initialize batch processor
        self.batch_processor = BatchProcessor(batch_size=32)
        
        # Initialize performance monitor
        self.monitor = PerformanceMonitor()
        
        print("RAG Performance Optimizer initialized")
    
    def optimize_query(self, query: str, vector_store, **kwargs) -> List[Dict[str, Any]]:
        """Optimized query with caching"""
        # Create cache key
        cache_key = self._create_cache_key(query, kwargs)
        
        # Check cache
        cached_result = self.query_cache.get(cache_key)
        if cached_result is not None:
            return cached_result
        
        # Execute query
        with self.monitor.time_context('vector_search'):
            result = vector_store.search(query, **kwargs)
        
        # Cache result
        self.query_cache.put(cache_key, result)
        
        return result
    
    def optimize_batch_query(self, queries: List[str], vector_store, **kwargs) -> List[List[Dict[str, Any]]]:
        """Optimized batch query with caching"""
        cached_results = []
        uncached_queries = []
        uncached_indices = []
        
        # Check cache for each query
        for i, query in enumerate(queries):
            cache_key = self._create_cache_key(query, kwargs)
            cached_result = self.query_cache.get(cache_key)
            
            if cached_result is not None:
                cached_results.append((i, cached_result))
            else:
                uncached_queries.append(query)
                uncached_indices.append(i)
        
        # Process uncached queries in batch
        uncached_results = []
        if uncached_queries:
            with self.monitor.time_context('batch_vector_search'):
                uncached_results = self.batch_processor.process_searches(
                    uncached_queries, vector_store, **kwargs
                )
            
            # Cache new results
            for query, result in zip(uncached_queries, uncached_results):
                cache_key = self._create_cache_key(query, kwargs)
                self.query_cache.put(cache_key, result)
        
        # Combine results in original order
        final_results = [None] * len(queries)
        
        # Fill cached results
        for i, result in cached_results:
            final_results[i] = result
        
        # Fill uncached results
        for i, result in zip(uncached_indices, uncached_results):
            final_results[i] = result
        
        return final_results
    
    def _create_cache_key(self, query: str, kwargs: Dict) -> str:
        """Create cache key from query and parameters"""
        key_data = f"{query.lower().strip()}_{str(sorted(kwargs.items()))}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get comprehensive performance statistics"""
        return {
            'query_cache': self.query_cache.stats(),
            'embedding_cache': self.embedding_cache.stats(),
            'performance_metrics': self.monitor.get_stats()
        }
    
    def clear_caches(self):
        """Clear all caches"""
        self.query_cache.clear()
        self.embedding_cache.clear()
        print("All performance caches cleared")
    
    def save_caches(self):
        """Save all caches to disk"""
        self.query_cache.save()
        self.embedding_cache.save()
        print("All caches saved to disk")

# Global optimizer instance
_rag_optimizer = None

def get_rag_optimizer() -> RAGOptimizer:
    """Get or create global RAG optimizer instance"""
    global _rag_optimizer
    if _rag_optimizer is None:
        _rag_optimizer = RAGOptimizer()
    return _rag_optimizer

# Convenience functions
def optimize_vector_search(query: str, vector_store, **kwargs):
    """Optimized vector search with caching"""
    optimizer = get_rag_optimizer()
    return optimizer.optimize_query(query, vector_store, **kwargs)

def optimize_batch_search(queries: List[str], vector_store, **kwargs):
    """Optimized batch vector search with caching"""
    optimizer = get_rag_optimizer()
    return optimizer.optimize_batch_query(queries, vector_store, **kwargs)

def get_performance_stats():
    """Get performance statistics"""
    optimizer = get_rag_optimizer()
    return optimizer.get_performance_stats()

def clear_performance_caches():
    """Clear performance caches"""
    optimizer = get_rag_optimizer()
    optimizer.clear_caches()