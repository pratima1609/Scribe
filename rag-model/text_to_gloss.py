"""
Optimized Text to Gloss Conversion Module
Converts natural language text to sign language glosses with improved tokenization
"""
import re
from typing import List, Dict, Set
import json
import config

class TextToGlossConverter:
    """Convert natural language text to sign language glosses with optimized tokenization"""
    
    def __init__(self):
        """Initialize the converter with common word mappings"""
        # Load tokenizer for better text processing
        try:
            from sentence_transformers import SentenceTransformer
            # Use sentence-transformers tokenizer for better tokenization
            self.tokenizer_model = SentenceTransformer(config.EMBEDDING_MODEL)
            self.use_advanced_tokenization = True
        except:
            self.use_advanced_tokenization = False
            self.tokenizer_model = None
        
        # Common word to gloss mappings
        self.word_to_gloss = {
            # Pronouns
            "i": "I", "me": "I", "my": "MY", "mine": "MY",
            "you": "YOU", "your": "YOUR", "yours": "YOUR",
            "he": "HE", "she": "SHE", "his": "HIS", "her": "HER",
            "we": "WE", "our": "OUR", "they": "THEY", "their": "THEIR",
            
            # Common verbs
            "am": "BE", "is": "BE", "are": "BE", "was": "BE", "were": "BE",
            "have": "HAVE", "has": "HAVE", "had": "HAVE",
            "do": "DO", "does": "DO", "did": "DO",
            "will": "WILL", "would": "WILL",
            "can": "CAN", "could": "CAN",
            "want": "WANT", "need": "NEED", "like": "LIKE", "love": "LOVE",
            "know": "KNOW", "think": "THINK", "see": "SEE",
            "go": "GO", "come": "COME", "eat": "EAT", "drink": "DRINK",
            "sleep": "SLEEP", "work": "WORK", "study": "STUDY",
            "learn": "LEARN", "teach": "TEACH", "help": "HELP",
            "make": "MAKE", "give": "GIVE", "take": "TAKE", "get": "GET",
            
            # Common nouns
            "water": "WATER", "food": "FOOD", "home": "HOME", "house": "HOUSE",
            "school": "SCHOOL", "college": "COLLEGE", "university": "UNIVERSITY",
            "work": "WORK", "job": "JOB", "family": "FAMILY", "friend": "FRIEND",
            "mother": "MOTHER", "mom": "MOTHER", "father": "FATHER", "dad": "FATHER",
            "brother": "BROTHER", "sister": "SISTER", "child": "CHILD", "children": "CHILD",
            "boy": "BOY", "girl": "GIRL", "man": "MAN", "woman": "WOMAN",
            "people": "PEOPLE", "person": "PERSON",
            "book": "BOOK", "pen": "PEN", "paper": "PAPER",
            "phone": "PHONE", "computer": "COMPUTER",
            "car": "CAR", "bus": "BUS", "train": "TRAIN",
            
            # Greetings & Common phrases
            "hello": "HELLO", "hi": "HELLO",
            "goodbye": "GOODBYE", "bye": "GOODBYE",
            "please": "PLEASE", "sorry": "SORRY", "excuse": "EXCUSE",
            "welcome": "WELCOME",
            "yes": "YES", "no": "NO", "ok": "OK", "okay": "OK",
            "good": "GOOD", "bad": "BAD", "nice": "NICE",
            "beautiful": "BEAUTIFUL", "happy": "HAPPY", "sad": "SAD", "angry": "ANGRY",
            
            # Thank you phrase
            "thank": "THANK", "thanks": "THANK-YOU",
            
            # Question words
            "what": "WHAT", "where": "WHERE", "when": "WHEN",
            "who": "WHO", "why": "WHY", "how": "HOW", "which": "WHICH",
            
            # Numbers
            "one": "ONE", "two": "TWO", "three": "THREE", "four": "FOUR",
            "five": "FIVE", "six": "SIX", "seven": "SEVEN",
            "eight": "EIGHT", "nine": "NINE", "ten": "TEN",
            
            # Time
            "today": "TODAY", "tomorrow": "TOMORROW", "yesterday": "YESTERDAY",
            "now": "NOW", "later": "LATER",
            "morning": "MORNING", "afternoon": "AFTERNOON",
            "evening": "EVENING", "night": "NIGHT",
            "day": "DAY", "week": "WEEK", "month": "MONTH", "year": "YEAR",
            
            # Common adjectives
            "big": "BIG", "small": "SMALL", "hot": "HOT", "cold": "COLD",
            "new": "NEW", "old": "OLD", "young": "YOUNG",
            "fast": "FAST", "slow": "SLOW", "easy": "EASY", "hard": "HARD", "difficult": "HARD",
            
            # Others
            "all": "ALL", "some": "SOME", "many": "MANY", "much": "MANY",
            "more": "MORE", "less": "LESS",
            "to": "TO", "for": "FOR", "with": "WITH", "from": "FROM",
            "in": "IN", "on": "ON", "at": "AT", "by": "BY",
            "and": "AND", "or": "OR", "but": "BUT", "not": "NOT",
        }
        
        # Multi-word phrases (ordered by length, longest first)
        self.phrase_to_gloss = {
            "nice to meet you": "NICE MEET YOU",
            "good morning": "GOOD-MORNING",
            "good night": "GOOD-NIGHT",
            "good afternoon": "GOOD-AFTERNOON",
            "good evening": "GOOD-EVENING",
            "how are you": "HOW YOU",
            "see you": "SEE YOU",
            "i love you": "I LOVE YOU",
            "thank you": "THANK-YOU",
            "thank-you": "THANK-YOU",
        }
        
        # Create lookup sets for faster matching
        self.phrase_keys = sorted(self.phrase_to_gloss.keys(), key=len, reverse=True)
        self.word_keys = set(self.word_to_gloss.keys())
    
    def _advanced_tokenize(self, text: str) -> List[str]:
        """Use sentence-transformers tokenizer for better tokenization"""
        if not self.use_advanced_tokenization:
            return text.split()
        
        try:
            # Tokenize using the model's tokenizer
            tokens = self.tokenizer_model.tokenizer.tokenize(text.lower())
            # Convert subword tokens back to words
            words = []
            current_word = ""
            for token in tokens:
                if token.startswith("##"):
                    current_word += token[2:]
                else:
                    if current_word:
                        words.append(current_word)
                    current_word = token.replace("##", "")
            if current_word:
                words.append(current_word)
            return words
        except:
            # Fallback to simple tokenization
            return text.split()
    
    def preprocess_text(self, text: str) -> str:
        """Clean and normalize input text with improved preprocessing"""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Handle contractions
        contractions = {
            "i'm": "i am", "you're": "you are", "he's": "he is", "she's": "she is",
            "it's": "it is", "we're": "we are", "they're": "they are",
            "i've": "i have", "you've": "you have", "we've": "we have",
            "i'll": "i will", "you'll": "you will", "he'll": "he will",
            "won't": "will not", "can't": "can not", "don't": "do not",
            "doesn't": "does not", "didn't": "did not", "isn't": "is not",
            "aren't": "are not", "wasn't": "was not", "weren't": "were not"
        }
        
        for contraction, expansion in contractions.items():
            text = text.replace(contraction, expansion)
        
        # Remove extra spaces and normalize whitespace
        text = ' '.join(text.split())
        
        # Remove punctuation except hyphens (for multi-word glosses)
        text = re.sub(r'[^\w\s-]', ' ', text)
        
        # Clean up multiple spaces
        text = ' '.join(text.split())
        
        return text.strip()
    
    def convert_to_gloss(self, text: str) -> List[str]:
        """
        Convert natural language text to sign language glosses with optimized tokenization
        
        Args:
            text: Input text in natural language
            
        Returns:
            List of gloss tokens
        """
        if not text or not text.strip():
            return []
        
        # Preprocess
        text = self.preprocess_text(text)
        
        if not text:
            return []
        
        # Check for multi-word phrases first (longest first)
        phrase_markers = {}
        marker_counter = 0
        
        for phrase in self.phrase_keys:
            if phrase in text:
                marker = f"__PHRASE_{marker_counter}__"
                phrase_markers[marker] = self.phrase_to_gloss[phrase]
                text = text.replace(phrase, marker, 1)  # Replace only first occurrence
                marker_counter += 1
        
        # Tokenize using advanced tokenization if available
        if self.use_advanced_tokenization:
            words = self._advanced_tokenize(text)
        else:
            words = text.split()
        
        # Convert each word/token to gloss
        glosses = []
        for word in words:
            word = word.strip()
            if not word:
                continue
            
            # Handle phrase markers
            if word.startswith("__PHRASE_") and word.endswith("__"):
                gloss = phrase_markers.get(word, word.upper())
                glosses.append(gloss)
            elif word in self.word_to_gloss:
                glosses.append(self.word_to_gloss[word])
            else:
                # Unknown words - convert to uppercase as gloss
                # Remove any remaining markers
                clean_word = word.replace("__", "").strip()
                if clean_word:
                    glosses.append(clean_word.upper())
        
        return glosses
    
    def add_custom_mapping(self, word: str, gloss: str):
        """Add a custom word-to-gloss mapping"""
        self.word_to_gloss[word.lower()] = gloss
        self.word_keys.add(word.lower())
    
    def add_custom_phrase(self, phrase: str, gloss: str):
        """Add a custom phrase-to-gloss mapping"""
        self.phrase_to_gloss[phrase.lower()] = gloss
        self.phrase_keys = sorted(self.phrase_to_gloss.keys(), key=len, reverse=True)
    
    def get_gloss_string(self, text: str) -> str:
        """Convert text to space-separated gloss string"""
        glosses = self.convert_to_gloss(text)
        return ' '.join(glosses)
    
    def batch_convert_to_gloss(self, texts: List[str]) -> List[List[str]]:
        """
        Convert multiple texts to glosses efficiently
        
        Args:
            texts: List of input texts
            
        Returns:
            List of gloss lists
        """
        return [self.convert_to_gloss(text) for text in texts]


# Global instance
_converter = None

def get_text_to_gloss_converter() -> TextToGlossConverter:
    """Get or create global converter instance"""
    global _converter
    if _converter is None:
        _converter = TextToGlossConverter()
    return _converter
