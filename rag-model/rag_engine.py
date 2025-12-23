"""
RAG Engine for Sign Language Retrieval
Main engine that orchestrates the entire retrieval pipeline
"""
from typing import List, Dict, Any, Optional
import config
from text_to_gloss import get_text_to_gloss_converter
from vector_store import get_vector_store
from llm_fallback import get_llm_fallback


class SignLanguageRAG:
    """
    RAG Engine for Sign Language Retrieval
    
    Pipeline:
    1. User Text → Text to Gloss Conversion
    2. Gloss → Embedding
    3. Vector Search in Database
    4. If found: Return sign illustration(s)
    5. If not found: LLM fallback for explanation
    """
    
    def __init__(self, enable_emotion_enhancement: bool = True):
        """Initialize the RAG engine"""
        print("Initializing Sign Language RAG Engine...")
        
        self.text_to_gloss = get_text_to_gloss_converter()
        self.vector_store = get_vector_store()
        self.llm_fallback = get_llm_fallback()
        
        # Initialize emotion enhancer (lazy loading)
        self.emotion_enabled = enable_emotion_enhancement
        self._emotion_enhancer = None
        
        print("RAG Engine initialized successfully")
        print(f"Database contains {self.vector_store.get_count()} signs")
        print(f"Emotion enhancement: {'enabled' if self.emotion_enabled else 'disabled'}")
    
    def _get_emotion_enhancer(self):
        """Lazy load emotion enhancer"""
        if self._emotion_enhancer is None and self.emotion_enabled:
            try:
                from emotion_enhancer import get_emotion_enhancer
                self._emotion_enhancer = get_emotion_enhancer()
            except ImportError as e:
                print(f"Warning: Could not load emotion enhancer: {e}")
                self.emotion_enabled = False
        return self._emotion_enhancer
    
    def retrieve_signs(self, user_text: str, language: str = config.DEFAULT_LANGUAGE,
                       top_k: int = config.TOP_K_RESULTS, apply_emotion: bool = True,
                       emotion: Optional[str] = None) -> Dict[str, Any]:
        """
        Main retrieval pipeline with emotion enhancement
        
        Args:
            user_text: Natural language text from user
            language: Target sign language
            top_k: Number of results per gloss
            apply_emotion: Whether to apply emotion enhancement
            emotion: Specific emotion to apply (auto-detected if None)
            
        Returns:
            Dictionary containing:
                - input_text: Original user input
                - glosses: List of extracted glosses
                - results: List of retrieved signs for each gloss
                - fallbacks: LLM responses for glosses not found
                - emotion_enhanced: Whether emotion enhancement was applied
        """
        print(f"\n{'='*60}")
        print(f"Processing: '{user_text}'")
        print(f"{'='*60}")
        
        # Step 1: Convert text to glosses
        print("\nStep 1: Text → Gloss Conversion")
        glosses = self.text_to_gloss.convert_to_gloss(user_text)
        gloss_string = ' '.join(glosses)
        print(f"Glosses: {gloss_string}")
        
        # Step 2 & 3: Search for each gloss in vector database (optimized batch search)
        print("\nStep 2 & 3: Vector Search")
        results = []
        fallbacks = []
        emotion_enhanced_count = 0
        
        # Use batch search for better performance when multiple glosses
        if len(glosses) > 1:
            # Batch search for all glosses at once
            batch_results = self.vector_store.batch_search(
                queries=glosses,
                top_k=top_k,
                language=language
            )
            
            for gloss, matches in zip(glosses, batch_results):
                print(f"\nSearching for: {gloss}")
                
                if matches and matches[0]['similarity'] >= config.SIMILARITY_THRESHOLD:
                    # Found good match(es)
                    print(f"✓ Found {len(matches)} match(es)")
                    for i, match in enumerate(matches):
                        print(f"  {i+1}. {match['gloss']} (similarity: {match['similarity']:.3f})")
                        
                        # Apply emotion enhancement if enabled
                        enhanced_match = match.copy()
                        if apply_emotion and self.emotion_enabled:
                            enhancer = self._get_emotion_enhancer()
                            if enhancer:
                                try:
                                    enhancement_result = enhancer.enhance_with_emotion(
                                        base_image_url=match['illustration_url'],
                                        gloss=match['gloss'],
                                        emotion=emotion,
                                        text=user_text,
                                        language=language
                                    )
                                    enhanced_match['emotion_enhanced'] = True
                                    enhanced_match['emotion'] = enhancement_result['emotion']
                                    enhanced_match['enhanced_image'] = enhancement_result['image']
                                    enhanced_match['emotion_cached'] = enhancement_result['cached']
                                    emotion_enhanced_count += 1
                                    print(f"    → Emotion enhanced: {enhancement_result['emotion']} ({'cached' if enhancement_result['cached'] else 'generated'})")
                                except Exception as e:
                                    print(f"    → Warning: Emotion enhancement failed: {e}")
                                    enhanced_match['emotion_enhanced'] = False
                            else:
                                enhanced_match['emotion_enhanced'] = False
                        else:
                            enhanced_match['emotion_enhanced'] = False
                        
                        results.append({
                            'query_gloss': gloss,
                            'matched': True,
                            **enhanced_match
                        })
                else:
                    # Not found or low similarity - use LLM fallback
                    print(f"✗ Not found in database (using LLM fallback)")
                    fallback_response = self.llm_fallback.generate_sign_explanation(
                        gloss, language
                    )
                    fallbacks.append({
                        'query_gloss': gloss,
                        'matched': False,
                        **fallback_response
                    })
        else:
            # Single gloss - use regular search
            for gloss in glosses:
                print(f"\nSearching for: {gloss}")
                
                # Search in vector store
                matches = self.vector_store.search(
                    query=gloss,
                    top_k=top_k,
                    language=language
                )
                
                if matches and matches[0]['similarity'] >= config.SIMILARITY_THRESHOLD:
                    # Found good match(es)
                    print(f"✓ Found {len(matches)} match(es)")
                    for i, match in enumerate(matches):
                        print(f"  {i+1}. {match['gloss']} (similarity: {match['similarity']:.3f})")
                        
                        # Apply emotion enhancement if enabled
                        enhanced_match = match.copy()
                        if apply_emotion and self.emotion_enabled:
                            enhancer = self._get_emotion_enhancer()
                            if enhancer:
                                try:
                                    enhancement_result = enhancer.enhance_with_emotion(
                                        base_image_url=match['illustration_url'],
                                        gloss=match['gloss'],
                                        emotion=emotion,
                                        text=user_text,
                                        language=language
                                    )
                                    enhanced_match['emotion_enhanced'] = True
                                    enhanced_match['emotion'] = enhancement_result['emotion']
                                    enhanced_match['enhanced_image'] = enhancement_result['image']
                                    enhanced_match['emotion_cached'] = enhancement_result['cached']
                                    emotion_enhanced_count += 1
                                    print(f"    → Emotion enhanced: {enhancement_result['emotion']} ({'cached' if enhancement_result['cached'] else 'generated'})")
                                except Exception as e:
                                    print(f"    → Warning: Emotion enhancement failed: {e}")
                                    enhanced_match['emotion_enhanced'] = False
                            else:
                                enhanced_match['emotion_enhanced'] = False
                        else:
                            enhanced_match['emotion_enhanced'] = False
                        
                        results.append({
                            'query_gloss': gloss,
                            'matched': True,
                            **enhanced_match
                        })
                else:
                    # Not found or low similarity - use LLM fallback
                    print(f"✗ Not found in database (using LLM fallback)")
                    fallback_response = self.llm_fallback.generate_sign_explanation(
                        gloss, language
                    )
                    fallbacks.append({
                        'query_gloss': gloss,
                        'matched': False,
                        **fallback_response
                    })
        
        # Step 4: Prepare final response
        response = {
            'input_text': user_text,
            'glosses': glosses,
            'gloss_string': gloss_string,
            'language': language,
            'found_signs': results,
            'missing_signs': fallbacks,
            'total_glosses': len(glosses),
            'found_count': len(results),
            'missing_count': len(fallbacks),
            'emotion_enhanced': apply_emotion and self.emotion_enabled,
            'emotion_enhanced_count': emotion_enhanced_count
        }
        
        print(f"\n{'='*60}")
        print(f"Results: {len(results)} found, {len(fallbacks)} missing")
        if apply_emotion and self.emotion_enabled:
            print(f"Emotion enhanced: {emotion_enhanced_count} signs")
        print(f"{'='*60}\n")
        
        return response
    
    def retrieve_single_gloss(self, gloss: str, language: str = config.DEFAULT_LANGUAGE,
                            top_k: int = config.TOP_K_RESULTS) -> Dict[str, Any]:
        """
        Retrieve a single gloss (skip text-to-gloss conversion)
        
        Args:
            gloss: Sign gloss to search for
            language: Target sign language
            top_k: Number of results to return
            
        Returns:
            Search results
        """
        matches = self.vector_store.search(
            query=gloss,
            top_k=top_k,
            language=language
        )
        
        if matches and matches[0]['similarity'] >= config.SIMILARITY_THRESHOLD:
            return {
                'gloss': gloss,
                'found': True,
                'matches': matches
            }
        else:
            fallback = self.llm_fallback.generate_sign_explanation(gloss, language)
            return {
                'gloss': gloss,
                'found': False,
                'fallback': fallback
            }
    
    def add_sign_to_database(self, sign_data: Dict[str, Any]) -> str:
        """
        Add a new sign to the database
        
        Args:
            sign_data: Sign information dictionary
            
        Returns:
            ID of added sign
        """
        return self.vector_store.add_sign(sign_data)
    
    def add_signs_batch(self, signs_data: List[Dict[str, Any]]) -> List[str]:
        """
        Add multiple signs to the database
        
        Args:
            signs_data: List of sign information dictionaries
            
        Returns:
            List of IDs of added signs
        """
        return self.vector_store.add_signs_batch(signs_data)
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get statistics about the database"""
        all_signs = self.vector_store.list_all_signs()
        
        # Count by language
        language_counts = {}
        for sign in all_signs:
            lang = sign['language']
            language_counts[lang] = language_counts.get(lang, 0) + 1
        
        return {
            'total_signs': len(all_signs),
            'languages': language_counts,
            'glosses': [sign['gloss'] for sign in all_signs]
        }
    
    def list_all_glosses(self) -> List[str]:
        """List all available glosses in the database"""
        all_signs = self.vector_store.list_all_signs()
        return sorted(list(set([sign['gloss'] for sign in all_signs])))


# Global instance
_rag_engine = None

def get_rag_engine() -> SignLanguageRAG:
    """Get or create global RAG engine instance"""
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = SignLanguageRAG()
    return _rag_engine

