"""
Optimized Vector Store Module
Manages the ChromaDB vector database with caching and optimized search
"""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional, Any
import numpy as np
import json
import config
from embeddings import get_embedding_generator
import hashlib
from functools import lru_cache
import time

class SignLanguageVectorStore:
    """Vector store for sign language illustrations with optimized search"""
    
    def __init__(self, persist_directory: str = config.CHROMA_PERSIST_DIR):
        """Initialize ChromaDB vector store"""
        print(f"Initializing vector store at: {persist_directory}")
        
        # Initialize ChromaDB client (persistent)
        try:
            self.client = chromadb.PersistentClient(path=persist_directory)
        except Exception:
            # Fallback for older chromadb versions
            self.client = chromadb.Client(Settings(
                persist_directory=persist_directory,
                anonymized_telemetry=False
            ))
        
        # Get or create collection with optimized settings
        self.collection = self.client.get_or_create_collection(
            name=config.COLLECTION_NAME,
            metadata={"description": "Sign language illustrations with embeddings"},
            # Optimize for search performance
            embedding_function=None  # We provide embeddings directly
        )
        
        # Initialize embedding generator
        self.embedding_generator = get_embedding_generator()
        
        # Search cache for frequently queried glosses
        self.search_cache: Dict[str, List[Dict[str, Any]]] = {}
        self.cache_max_size = 1000  # Maximum cached queries
        
        # Initialize performance optimizer
        try:
            from performance_optimizer import get_rag_optimizer
            self.optimizer = get_rag_optimizer()
            self.use_optimizer = False  # Temporarily disable due to recursion issue
        except ImportError:
            self.optimizer = None
            self.use_optimizer = False
        
        print(f"Vector store initialized. Collection size: {self.collection.count()}")
        print(f"Performance optimizer: {'enabled' if self.use_optimizer else 'disabled'}")
    
    def _get_cache_key(self, query: str, top_k: int, language: Optional[str]) -> str:
        """Generate cache key for search query"""
        key_str = f"{query.lower()}_{top_k}_{language or 'all'}"
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def add_sign(self, sign_data: Dict[str, Any]) -> str:
        """
        Add a single sign to the vector store
        
        Args:
            sign_data: Dictionary containing sign information
                Required: gloss, illustration_url
                Optional: language, type, handshape, motion, description
        
        Returns:
            ID of the added sign
        """
        gloss = sign_data['gloss']
        
        # Generate embedding for the gloss (with caching)
        embedding = self.embedding_generator.generate_embedding(gloss)
        
        # Prepare metadata
        metadata = {
            'gloss': gloss,
            'language': sign_data.get('language', config.DEFAULT_LANGUAGE),
            'illustration_url': sign_data['illustration_url'],
            'type': sign_data.get('type', 'image'),
            'handshape': sign_data.get('handshape', ''),
            'motion': sign_data.get('motion', ''),
            'description': sign_data.get('description', '')
        }
        
        # Generate unique ID
        sign_id = f"{metadata['language']}_{gloss}"
        
        # Add to collection
        self.collection.add(
            embeddings=[embedding.tolist()],
            metadatas=[metadata],
            documents=[gloss],
            ids=[sign_id]
        )
        
        # Clear search cache when new data is added
        self.search_cache.clear()
        
        return sign_id
    
    def add_signs_batch(self, signs_data: List[Dict[str, Any]]) -> List[str]:
        """
        Add multiple signs to the vector store with optimized batch processing
        
        Args:
            signs_data: List of sign data dictionaries
            
        Returns:
            List of IDs of added signs
        """
        if not signs_data:
            return []
        
        print(f"Adding {len(signs_data)} signs to vector store...")
        
        # Extract glosses
        glosses = [sign['gloss'] for sign in signs_data]
        
        # Generate embeddings in batch (with caching)
        embeddings = self.embedding_generator.generate_embeddings(
            glosses,
            batch_size=32  # Optimized batch size
        )
        
        # Prepare data for batch insertion
        ids = []
        metadatas = []
        documents = []
        
        for i, sign_data in enumerate(signs_data):
            gloss = sign_data['gloss']
            
            # Prepare metadata
            metadata = {
                'gloss': gloss,
                'language': sign_data.get('language', config.DEFAULT_LANGUAGE),
                'illustration_url': sign_data['illustration_url'],
                'type': sign_data.get('type', 'image'),
                'handshape': sign_data.get('handshape', ''),
                'motion': sign_data.get('motion', ''),
                'description': sign_data.get('description', '')
            }
            
            sign_id = f"{metadata['language']}_{gloss}"
            
            ids.append(sign_id)
            metadatas.append(metadata)
            documents.append(gloss)
        
        # Add to collection in batch
        self.collection.add(
            embeddings=embeddings.tolist(),
            metadatas=metadatas,
            documents=documents,
            ids=ids
        )
        
        # Clear search cache when new data is added
        self.search_cache.clear()
        
        print(f"Successfully added {len(signs_data)} signs")
        return ids
    
    def search(self, query: str, top_k: int = config.TOP_K_RESULTS, 
               language: Optional[str] = None, use_cache: bool = True) -> List[Dict[str, Any]]:
        """
        Optimized search for signs matching the query with caching
        
        Args:
            query: Search query (text or gloss)
            top_k: Number of top results to return
            language: Filter by language (optional)
            use_cache: Whether to use search cache
            
        Returns:
            List of matching signs with metadata and similarity scores
        """
        if not query or not query.strip():
            return []
        
        # Use performance optimizer if available
        if self.use_optimizer and self.optimizer:
            return self.optimizer.optimize_query(
                query, self, top_k=top_k, language=language, use_cache=use_cache
            )
        
        # Fallback to original implementation
        return self._search_original(query, top_k, language, use_cache)
    
    def _search_original(self, query: str, top_k: int, language: Optional[str], use_cache: bool) -> List[Dict[str, Any]]:
        """Original search implementation (fallback)"""
        if not query or not query.strip():
            return []
        
        # Check cache
        if use_cache:
            cache_key = self._get_cache_key(query, top_k, language)
            if cache_key in self.search_cache:
                return self.search_cache[cache_key]
        
        # Generate query embedding (with caching)
        query_embedding = self.embedding_generator.generate_embedding(query)
        
        # Prepare where clause for language filter
        where_clause = None
        if language:
            where_clause = {"language": language}
        
        # Search in collection with optimized parameters
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(top_k * 2, 20),  # Get more results for better filtering
            where=where_clause
        )
        
        # Format results
        formatted_results = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                distance = results['distances'][0][i]
                similarity = 1 - distance  # Convert distance to similarity
                
                # Filter by similarity threshold
                if similarity >= config.SIMILARITY_THRESHOLD:
                    result = {
                        'id': results['ids'][0][i],
                        'gloss': results['metadatas'][0][i]['gloss'],
                        'language': results['metadatas'][0][i]['language'],
                        'illustration_url': results['metadatas'][0][i]['illustration_url'],
                        'type': results['metadatas'][0][i]['type'],
                        'handshape': results['metadatas'][0][i].get('handshape', ''),
                        'motion': results['metadatas'][0][i].get('motion', ''),
                        'description': results['metadatas'][0][i].get('description', ''),
                        'similarity': similarity,
                        'distance': distance
                    }
                    formatted_results.append(result)
        
        # Sort by similarity (descending) and limit to top_k
        formatted_results.sort(key=lambda x: x['similarity'], reverse=True)
        formatted_results = formatted_results[:top_k]
        
        # Cache result
        if use_cache and len(self.search_cache) < self.cache_max_size:
            cache_key = self._get_cache_key(query, top_k, language)
            self.search_cache[cache_key] = formatted_results
        
        return formatted_results
    
    def batch_search(self, queries: List[str], top_k: int = config.TOP_K_RESULTS,
                    language: Optional[str] = None) -> List[List[Dict[str, Any]]]:
        """
        Batch search for multiple queries efficiently with performance optimization
        
        Args:
            queries: List of search queries
            top_k: Number of top results per query
            language: Filter by language (optional)
            
        Returns:
            List of result lists, one per query
        """
        if not queries:
            return []
        
        # Use performance optimizer if available
        if self.use_optimizer and self.optimizer:
            return self.optimizer.optimize_batch_query(
                queries, self, top_k=top_k, language=language
            )
        
        # Fallback to original batch implementation
        return self._batch_search_original(queries, top_k, language)
    
    def _batch_search_original(self, queries: List[str], top_k: int, language: Optional[str]) -> List[List[Dict[str, Any]]]:
        """Original batch search implementation (fallback)"""
        if not queries:
            return []
        
        # Generate embeddings for all queries in batch
        query_embeddings = self.embedding_generator.generate_embeddings(queries)
        
        # Prepare where clause
        where_clause = None
        if language:
            where_clause = {"language": language}
        
        # Batch query
        results = self.collection.query(
            query_embeddings=query_embeddings.tolist(),
            n_results=min(top_k * 2, 20),
            where=where_clause
        )
        
        # Format results for each query
        all_results = []
        for query_idx in range(len(queries)):
            formatted_results = []
            if results['ids'] and len(results['ids'][query_idx]) > 0:
                for i in range(len(results['ids'][query_idx])):
                    distance = results['distances'][query_idx][i]
                    similarity = 1 - distance
                    
                    if similarity >= config.SIMILARITY_THRESHOLD:
                        result = {
                            'id': results['ids'][query_idx][i],
                            'gloss': results['metadatas'][query_idx][i]['gloss'],
                            'language': results['metadatas'][query_idx][i]['language'],
                            'illustration_url': results['metadatas'][query_idx][i]['illustration_url'],
                            'type': results['metadatas'][query_idx][i]['type'],
                            'handshape': results['metadatas'][query_idx][i].get('handshape', ''),
                            'motion': results['metadatas'][query_idx][i].get('motion', ''),
                            'description': results['metadatas'][query_idx][i].get('description', ''),
                            'similarity': similarity,
                            'distance': distance
                        }
                        formatted_results.append(result)
            
            formatted_results.sort(key=lambda x: x['similarity'], reverse=True)
            formatted_results = formatted_results[:top_k]
            all_results.append(formatted_results)
        
        return all_results
    
    def get_sign_by_gloss(self, gloss: str, language: str = config.DEFAULT_LANGUAGE) -> Optional[Dict[str, Any]]:
        """
        Get a specific sign by gloss and language
        
        Args:
            gloss: Sign gloss
            language: Sign language
            
        Returns:
            Sign data or None if not found
        """
        sign_id = f"{language}_{gloss}"
        
        try:
            result = self.collection.get(
                ids=[sign_id]
            )
            
            if result['ids']:
                return {
                    'id': result['ids'][0],
                    'gloss': result['metadatas'][0]['gloss'],
                    'language': result['metadatas'][0]['language'],
                    'illustration_url': result['metadatas'][0]['illustration_url'],
                    'type': result['metadatas'][0]['type'],
                    'handshape': result['metadatas'][0].get('handshape', ''),
                    'motion': result['metadatas'][0].get('motion', ''),
                    'description': result['metadatas'][0].get('description', '')
                }
        except Exception as e:
            print(f"Error retrieving sign {sign_id}: {e}")
        
        return None
    
    def delete_sign(self, sign_id: str):
        """Delete a sign from the vector store"""
        self.collection.delete(ids=[sign_id])
        self.search_cache.clear()  # Clear cache when data changes
    
    def clear_all(self):
        """Clear all signs from the vector store"""
        self.client.delete_collection(config.COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=config.COLLECTION_NAME,
            metadata={"description": "Sign language illustrations with embeddings"}
        )
        self.search_cache.clear()
        print("Vector store cleared")
    
    def get_count(self) -> int:
        """Get the number of signs in the vector store"""
        return self.collection.count()
    
    def list_all_signs(self) -> List[Dict[str, Any]]:
        """List all signs in the vector store"""
        result = self.collection.get()
        
        signs = []
        if result['ids']:
            for i in range(len(result['ids'])):
                sign = {
                    'id': result['ids'][i],
                    'gloss': result['metadatas'][i]['gloss'],
                    'language': result['metadatas'][i]['language'],
                    'illustration_url': result['metadatas'][i]['illustration_url'],
                    'type': result['metadatas'][i]['type'],
                    'handshape': result['metadatas'][i].get('handshape', ''),
                    'motion': result['metadatas'][i].get('motion', ''),
                    'description': result['metadatas'][i].get('description', '')
                }
                signs.append(sign)
        
        return signs
    
    def clear_search_cache(self):
        """Clear the search cache"""
        self.search_cache.clear()
        print("Search cache cleared")
    
    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics"""
        return {
            "search_cache_size": len(self.search_cache),
            "max_cache_size": self.cache_max_size
        }


# Global instance
_vector_store = None

def get_vector_store() -> SignLanguageVectorStore:
    """Get or create global vector store instance"""
    global _vector_store
    if _vector_store is None:
        _vector_store = SignLanguageVectorStore()
    return _vector_store
