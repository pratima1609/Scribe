"""
Optimized Embedding Generation Module
Handles text-to-vector conversion with caching and batch processing
"""
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union, Dict
import config
import hashlib
import pickle
from pathlib import Path

class EmbeddingGenerator:
    """Generate embeddings for text queries and sign glosses with caching"""
    
    def __init__(self, model_name: str = config.EMBEDDING_MODEL, enable_cache: bool = True):
        """Initialize the embedding model with optional caching"""
        print(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        self.enable_cache = enable_cache
        
        # Initialize cache
        self.cache: Dict[str, np.ndarray] = {}
        self.cache_file = Path(config.DATA_DIR) / "embedding_cache.pkl"
        
        # Load cache from disk if exists
        if self.enable_cache:
            self._load_cache()
        
        print(f"Embedding dimension: {self.embedding_dim}")
        print(f"Cache enabled: {self.enable_cache}, Cached embeddings: {len(self.cache)}")
    
    def _get_cache_key(self, text: str) -> str:
        """Generate cache key for text"""
        return hashlib.md5(text.lower().strip().encode()).hexdigest()
    
    def _load_cache(self):
        """Load embedding cache from disk"""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'rb') as f:
                    self.cache = pickle.load(f)
                print(f"Loaded {len(self.cache)} cached embeddings from disk")
        except Exception as e:
            print(f"Warning: Could not load cache: {e}")
            self.cache = {}
    
    def _save_cache(self):
        """Save embedding cache to disk"""
        try:
            self.cache_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.cache_file, 'wb') as f:
                pickle.dump(self.cache, f)
        except Exception as e:
            print(f"Warning: Could not save cache: {e}")
    
    def generate_embedding(self, text: str, use_cache: bool = True) -> np.ndarray:
        """
        Generate embedding for a single text with caching
        
        Args:
            text: Input text or gloss
            use_cache: Whether to use cache
            
        Returns:
            numpy array of embeddings
        """
        if not text or not text.strip():
            return np.zeros(self.embedding_dim)
        
        # Normalize text
        normalized_text = text.strip().lower()
        
        # Check cache
        if self.enable_cache and use_cache:
            cache_key = self._get_cache_key(normalized_text)
            if cache_key in self.cache:
                return self.cache[cache_key]
        
        # Generate embedding
        embedding = self.model.encode(
            normalized_text,
            convert_to_numpy=True,
            normalize_embeddings=True,  # Normalize for better cosine similarity
            show_progress_bar=False
        )
        
        # Store in cache
        if self.enable_cache and use_cache:
            cache_key = self._get_cache_key(normalized_text)
            self.cache[cache_key] = embedding
        
        return embedding
    
    def generate_embeddings(self, texts: List[str], batch_size: int = 32, 
                           use_cache: bool = True) -> np.ndarray:
        """
        Generate embeddings for multiple texts with batch processing and caching
        
        Args:
            texts: List of input texts or glosses
            batch_size: Batch size for processing
            use_cache: Whether to use cache
            
        Returns:
            numpy array of embeddings
        """
        if not texts:
            return np.array([])
        
        # Filter out empty texts
        valid_texts = [t.strip() if t else "" for t in texts]
        valid_indices = [i for i, t in enumerate(valid_texts) if t]
        
        if not valid_indices:
            return np.zeros((len(texts), self.embedding_dim))
        
        # Normalize texts
        normalized_texts = [texts[i].strip().lower() for i in valid_indices]
        
        # Check cache for each text
        embeddings_dict = {}
        texts_to_encode = []
        indices_to_encode = []
        
        for idx, text in zip(valid_indices, normalized_texts):
            if self.enable_cache and use_cache:
                cache_key = self._get_cache_key(text)
                if cache_key in self.cache:
                    embeddings_dict[idx] = self.cache[cache_key]
                    continue
            
            texts_to_encode.append(text)
            indices_to_encode.append(idx)
        
        # Generate embeddings for uncached texts in batches
        if texts_to_encode:
            new_embeddings = self.model.encode(
                texts_to_encode,
                convert_to_numpy=True,
                normalize_embeddings=True,
                batch_size=batch_size,
                show_progress_bar=len(texts_to_encode) > 100
            )
            
            # Store in cache and dictionary
            for text, embedding, idx in zip(texts_to_encode, new_embeddings, indices_to_encode):
                if self.enable_cache and use_cache:
                    cache_key = self._get_cache_key(text)
                    self.cache[cache_key] = embedding
                embeddings_dict[idx] = embedding
        
        # Build result array
        result = np.zeros((len(texts), self.embedding_dim))
        for idx, embedding in embeddings_dict.items():
            result[idx] = embedding
        
        return result
    
    def get_embedding_dim(self) -> int:
        """Get the dimension of embeddings"""
        return self.embedding_dim
    
    def clear_cache(self):
        """Clear the embedding cache"""
        self.cache = {}
        if self.cache_file.exists():
            self.cache_file.unlink()
        print("Embedding cache cleared")
    
    def save_cache(self):
        """Manually save cache to disk"""
        if self.enable_cache:
            self._save_cache()
    
    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics"""
        return {
            "cached_embeddings": len(self.cache),
            "cache_file_size": self.cache_file.stat().st_size if self.cache_file.exists() else 0
        }


# Global instance
_embedding_generator = None

def get_embedding_generator() -> EmbeddingGenerator:
    """Get or create global embedding generator instance"""
    global _embedding_generator
    if _embedding_generator is None:
        _embedding_generator = EmbeddingGenerator()
    return _embedding_generator
