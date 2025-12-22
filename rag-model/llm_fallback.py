"""
LLM Fallback Module
Provides LLM-based responses when signs are not found in the vector database
"""
from typing import Dict, Optional, List
import config

USE_NEW_GENAI = False
GENAI_AVAILABLE = False

try:
    from google import genai as genai_new
    USE_NEW_GENAI = True
    GENAI_AVAILABLE = True
except ImportError:
    try:
        import google.generativeai as genai_old
        GENAI_AVAILABLE = True
    except ImportError:
        GENAI_AVAILABLE = False
        print("Gemini library not available. LLM fallback will provide basic responses.")


class LLMFallback:
    """LLM-based fallback for missing sign language entries"""
    
    def __init__(self):
        """Initialize the LLM client"""
        self.gemini_available = GENAI_AVAILABLE and config.GEMINI_API_KEY
        self.use_new_genai = USE_NEW_GENAI

        if self.gemini_available:
            if self.use_new_genai:
                self.client = genai_new.Client(api_key=config.GEMINI_API_KEY)
                print("LLM fallback initialized with Gemini (google.genai)")
            else:
                genai_old.configure(api_key=config.GEMINI_API_KEY)
                self.client = genai_old.GenerativeModel(config.LLM_MODEL)
                print("LLM fallback initialized with Gemini (google.generativeai)")
        else:
            self.client = None
            print("LLM fallback initialized in basic mode (no Gemini API)")
    
    def generate_sign_explanation(self, gloss: str, language: str = config.DEFAULT_LANGUAGE) -> Dict[str, str]:
        """
        Generate an explanation for a sign that's not in the database
        
        Args:
            gloss: The sign gloss that wasn't found
            language: The sign language
            
        Returns:
            Dictionary with explanation and suggestions
        """
        if self.gemini_available and self.client:
            return self._generate_with_gemini(gloss, language)
        else:
            return self._generate_basic_response(gloss, language)
    
    def _generate_with_gemini(self, gloss: str, language: str) -> Dict[str, str]:
        """Generate explanation using Gemini API"""
        prompt = f"""You are a sign language expert. A user is looking for the sign \"{gloss}\" in {language} (sign language).
The sign is not currently in our database.

Please provide:
1. A brief explanation of how this sign might be performed in {language}
2. Any alternative signs or glosses that could convey a similar meaning
3. Common handshapes or movements that might be involved

Respond in JSON with keys: explanation (string), alternatives (array of strings), handshape_info (string)."""

        try:
            if self.use_new_genai:
                response = self.client.models.generate_content(
                    model=config.LLM_MODEL,
                    contents=f"You are a helpful sign language assistant.\n\n{prompt}",
                    generation_config={
                        "temperature": config.LLM_TEMPERATURE,
                        "max_output_tokens": config.MAX_TOKENS,
                    },
                )
                content = response.text or ""
            else:
                response = self.client.generate_content(
                    [
                        "You are a helpful sign language assistant.",
                        prompt
                    ],
                    generation_config={
                        "temperature": config.LLM_TEMPERATURE,
                        "max_output_tokens": config.MAX_TOKENS,
                    },
                )
                content = response.text or ""

            if not content:
                return self._generate_basic_response(gloss, language)

            try:
                import json
                result = json.loads(content)
            except Exception:
                result = {
                    "explanation": content,
                    "alternatives": [],
                    "handshape_info": ""
                }

            return {
                "gloss": gloss,
                "language": language,
                "found": False,
                "explanation": result.get("explanation", content),
                "alternatives": result.get("alternatives", []),
                "handshape_info": result.get("handshape_info", ""),
                "source": "LLM"
            }

        except Exception as e:
            print(f"Error calling Gemini API: {e}")
            return self._generate_basic_response(gloss, language)
    
    def _generate_basic_response(self, gloss: str, language: str) -> Dict[str, str]:
        """Generate basic response without LLM"""
        # Common sign patterns
        explanation = f"The sign '{gloss}' is not currently in our database."
        
        # Provide some basic guidance
        alternatives = []
        if any(word in gloss.lower() for word in ['thank', 'thanks']):
            alternatives = ["THANK-YOU", "GRATEFUL", "APPRECIATE"]
            explanation += " This appears to be a gratitude-related sign. In most sign languages, 'thank you' is signed by touching the chin or lips and moving the hand forward toward the person being thanked."
        
        elif any(word in gloss.lower() for word in ['hello', 'hi', 'greet']):
            alternatives = ["HELLO", "HI", "WAVE"]
            explanation += " This appears to be a greeting. Most greetings in sign language involve a wave or hand gesture near the head."
        
        elif any(word in gloss.lower() for word in ['help', 'assist']):
            alternatives = ["HELP", "SUPPORT", "ASSIST"]
            explanation += " This appears to be help-related. The sign for 'help' typically involves one hand supporting or lifting another."
        
        else:
            explanation += " Consider breaking down the concept into simpler signs or using fingerspelling for proper nouns."
        
        return {
            "gloss": gloss,
            "language": language,
            "found": False,
            "explanation": explanation,
            "alternatives": alternatives,
            "handshape_info": "Not available",
            "source": "Basic fallback"
        }
    
    def suggest_related_signs(self, glosses: List[str], available_signs: List[str]) -> Dict[str, List[str]]:
        """
        Suggest related signs from available signs for glosses not found
        
        Args:
            glosses: List of glosses to find alternatives for
            available_signs: List of signs available in the database
            
        Returns:
            Dictionary mapping glosses to suggested alternatives
        """
        suggestions = {}
        
        for gloss in glosses:
            similar = []
            gloss_lower = gloss.lower()
            
            # Simple string matching for suggestions
            for available in available_signs:
                available_lower = available.lower()
                
                # Check for partial matches or similar words
                if gloss_lower in available_lower or available_lower in gloss_lower:
                    similar.append(available)
                elif any(word in available_lower for word in gloss_lower.split('-')):
                    similar.append(available)
            
            suggestions[gloss] = similar[:3]  # Top 3 suggestions
        
        return suggestions


# Global instance
_llm_fallback = None

def get_llm_fallback() -> LLMFallback:
    """Get or create global LLM fallback instance"""
    global _llm_fallback
    if _llm_fallback is None:
        _llm_fallback = LLMFallback()
    return _llm_fallback


