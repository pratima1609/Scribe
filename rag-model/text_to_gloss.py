"""
Optimized Text to Gloss Conversion Module
Converts natural language text to sign language glosses with improved tokenization
Synchronized with available ISL word signs for accurate matching
"""
import re
from typing import List, Dict, Set, Optional
from pathlib import Path
import config

# All available sign glosses from ISL word signs folder (auto-synced)
AVAILABLE_SIGNS = {
    # Time
    "AFTERNOON", "EVENING", "MORNING", "TODAY", "TOMORROW", "YESTERDAY",
    # Body Parts
    "ARM", "EARS", "EYES", "FACE", "FINGERS", "HAIR", "HAND", "HEAD",
    "LEGS", "MOUTH", "NECK", "NOSE", "SHOULDER", "TEETH", "TONGUE",
    # Emotions
    "ANGRY", "ASHAMED", "BORED", "CALM", "CONFUSED", "EXCITED", "HAPPY",
    "NERVOUS", "SCARED", "SICK", "SURPRISED", "TIRED",
    # Actions
    "ANSWER", "BATH", "BRUSH-TEETH", "COMB-HAIR", "COME", "DANCE", "EAT",
    "GIVE", "GO", "HELP", "KNOW", "LEARN", "LIKE", "LISTEN", "LOSE", "LOVE",
    "NEED", "OPEN", "READ", "RUN", "SELL", "SING", "SIT", "SLEEP", "STAND",
    "TAKE", "THINK", "TRAVEL", "WAKE-UP", "WALK", "WANT", "WASH", "WATCH",
    "WORK", "WRITE",
    # People
    "BROTHER", "COUSIN", "DAUGHTER", "ENEMY", "FATHER", "FRIEND",
    "GRANDFATHER", "GRANDMOTHER", "HUSBAND", "ME", "MOTHER", "NEIGHBOR",
    "RELATIVE", "SISTER", "SON", "STUDENT", "TEACHER", "THEY", "UNCLE",
    "WE", "WIFE", "YOU",
    # Professions
    "DOCTOR", "DRIVER", "ENGINEER", "FARMER", "LAWYER", "MECHANIC",
    "NURSE", "PILOT", "POLICE", "SOLDIER",
    # Transport
    "AIRPLANE", "AMBULANCE", "BICYCLE", "BOAT", "BUS", "CAR", "MOTORCYCLE",
    "TAXI", "TRAIN", "TRUCK",
    # Places & Objects
    "BATHROOM", "BED", "BOOK", "BRIDGE", "CHAIR", "DOOR", "FLOOR",
    "FLOWER", "FURNITURE", "GRASS", "HOUSE", "KITCHEN", "MONEY", "MOUNTAIN",
    "OCEAN", "PAPER", "PENCIL", "QUESTION", "RIVER", "ROAD", "ROOF",
    "SCHOOL", "STATION", "STREET", "TABLE", "TREE", "WALL", "WATER",
    "WINDOW",
    # Weather & Nature
    "CLOUD", "FIRE", "MOON", "RAIN", "SNOW", "STAR", "SUN", "WIND",
    # Days
    "FRIDAY", "MONDAY", "THURSDAY", "TUESDAY", "WEDNESDAY",
    # Numbers
    "FIVE", "FOUR", "HUNDRED", "ONE", "TEN", "THOUSAND", "THREE", "TWO",
    # Sizes & Qualities
    "AGE", "BIG", "FAR", "HEALTHY", "PRICE", "QUICK", "SIZE", "SLOW", "SMALL",
    # Greetings & Common
    "FALSE", "GOOD-BYE", "GOOD-MORNING", "GOODBYE", "HELLO", "HERE",
    "THANK-YOU", "THERE", "TRUE", "WELCOME",
}


class TextToGlossConverter:
    """Convert natural language text to sign language glosses with optimized tokenization"""
    
    def __init__(self):
        """Initialize the converter with comprehensive word mappings synchronized with available signs"""
        # Load tokenizer for better text processing
        try:
            from sentence_transformers import SentenceTransformer
            self.tokenizer_model = SentenceTransformer(config.EMBEDDING_MODEL)
            self.use_advanced_tokenization = True
        except:
            self.use_advanced_tokenization = False
            self.tokenizer_model = None
        
        # Comprehensive word to gloss mappings based on available ISL signs
        self.word_to_gloss = {
            # Pronouns - mapped to available signs
            "i": "ME", "me": "ME", "my": "ME", "mine": "ME", "myself": "ME",
            "you": "YOU", "your": "YOU", "yours": "YOU", "yourself": "YOU",
            "we": "WE", "us": "WE", "our": "WE", "ours": "WE", "ourselves": "WE",
            "they": "THEY", "them": "THEY", "their": "THEY", "theirs": "THEY",
            
            # Body Parts
            "arm": "ARM", "arms": "ARM",
            "ear": "EARS", "ears": "EARS",
            "eye": "EYES", "eyes": "EYES",
            "face": "FACE", "faces": "FACE",
            "finger": "FINGERS", "fingers": "FINGERS",
            "hair": "HAIR",
            "hand": "HAND", "hands": "HAND",
            "head": "HEAD", "heads": "HEAD",
            "leg": "LEGS", "legs": "LEGS",
            "mouth": "MOUTH",
            "neck": "NECK",
            "nose": "NOSE",
            "shoulder": "SHOULDER", "shoulders": "SHOULDER",
            "tooth": "TEETH", "teeth": "TEETH",
            "tongue": "TONGUE",
            
            # Emotions and States
            "angry": "ANGRY", "anger": "ANGRY", "mad": "ANGRY", "furious": "ANGRY",
            "ashamed": "ASHAMED", "shame": "ASHAMED", "embarrassed": "ASHAMED",
            "bored": "BORED", "boring": "BORED",
            "calm": "CALM", "peaceful": "CALM", "relaxed": "CALM",
            "confused": "CONFUSED", "confusion": "CONFUSED", "puzzled": "CONFUSED",
            "excited": "EXCITED", "exciting": "EXCITED", "thrilled": "EXCITED",
            "happy": "HAPPY", "joy": "HAPPY", "joyful": "HAPPY", "glad": "HAPPY",
            "nervous": "NERVOUS", "anxious": "NERVOUS", "worried": "NERVOUS",
            "scared": "SCARED", "afraid": "SCARED", "fear": "SCARED", "frightened": "SCARED",
            "sick": "SICK", "ill": "SICK", "unwell": "SICK",
            "surprised": "SURPRISED", "surprise": "SURPRISED", "shocked": "SURPRISED",
            "tired": "TIRED", "exhausted": "TIRED", "sleepy": "TIRED", "fatigue": "TIRED",
            "healthy": "HEALTHY", "health": "HEALTHY", "well": "HEALTHY", "fine": "HEALTHY",
            
            # Actions - Verbs
            "answer": "ANSWER", "answered": "ANSWER", "answers": "ANSWER", "reply": "ANSWER",
            "bathe": "BATH", "bath": "BATH", "bathing": "BATH", "shower": "BATH",
            "brush": "BRUSH-TEETH", "brushing": "BRUSH-TEETH",
            "comb": "COMB-HAIR", "combing": "COMB-HAIR",
            "come": "COME", "came": "COME", "coming": "COME", "comes": "COME",
            "dance": "DANCE", "dancing": "DANCE", "danced": "DANCE",
            "eat": "EAT", "eating": "EAT", "ate": "EAT", "eats": "EAT", "eaten": "EAT",
            "give": "GIVE", "gave": "GIVE", "giving": "GIVE", "gives": "GIVE", "given": "GIVE",
            "go": "GO", "goes": "GO", "going": "GO", "went": "GO", "gone": "GO",
            "help": "HELP", "helped": "HELP", "helping": "HELP", "helps": "HELP",
            "know": "KNOW", "knew": "KNOW", "knowing": "KNOW", "knows": "KNOW", "known": "KNOW",
            "learn": "LEARN", "learned": "LEARN", "learning": "LEARN", "learns": "LEARN", "study": "LEARN",
            "like": "LIKE", "liked": "LIKE", "liking": "LIKE", "likes": "LIKE",
            "listen": "LISTEN", "listened": "LISTEN", "listening": "LISTEN", "listens": "LISTEN", "hear": "LISTEN",
            "lose": "LOSE", "lost": "LOSE", "losing": "LOSE", "loses": "LOSE",
            "love": "LOVE", "loved": "LOVE", "loving": "LOVE", "loves": "LOVE",
            "need": "NEED", "needed": "NEED", "needing": "NEED", "needs": "NEED", "require": "NEED",
            "open": "OPEN", "opened": "OPEN", "opening": "OPEN", "opens": "OPEN",
            "read": "READ", "reading": "READ", "reads": "READ",
            "run": "RUN", "ran": "RUN", "running": "RUN", "runs": "RUN",
            "sell": "SELL", "sold": "SELL", "selling": "SELL", "sells": "SELL",
            "sing": "SING", "sang": "SING", "singing": "SING", "sings": "SING", "sung": "SING",
            "sit": "SIT", "sat": "SIT", "sitting": "SIT", "sits": "SIT",
            "sleep": "SLEEP", "slept": "SLEEP", "sleeping": "SLEEP", "sleeps": "SLEEP",
            "stand": "STAND", "stood": "STAND", "standing": "STAND", "stands": "STAND",
            "take": "TAKE", "took": "TAKE", "taking": "TAKE", "takes": "TAKE", "taken": "TAKE",
            "think": "THINK", "thought": "THINK", "thinking": "THINK", "thinks": "THINK",
            "travel": "TRAVEL", "traveled": "TRAVEL", "travelling": "TRAVEL", "travels": "TRAVEL", "trip": "TRAVEL",
            "wake": "WAKE-UP", "woke": "WAKE-UP", "waking": "WAKE-UP", "awake": "WAKE-UP",
            "walk": "WALK", "walked": "WALK", "walking": "WALK", "walks": "WALK",
            "want": "WANT", "wanted": "WANT", "wanting": "WANT", "wants": "WANT", "wish": "WANT",
            "wash": "WASH", "washed": "WASH", "washing": "WASH", "washes": "WASH", "clean": "WASH",
            "watch": "WATCH", "watched": "WATCH", "watching": "WATCH", "watches": "WATCH", "see": "WATCH",
            "work": "WORK", "worked": "WORK", "working": "WORK", "works": "WORK",
            "write": "WRITE", "wrote": "WRITE", "writing": "WRITE", "writes": "WRITE", "written": "WRITE",
            
            # Family & People
            "brother": "BROTHER", "brothers": "BROTHER", "bro": "BROTHER",
            "cousin": "COUSIN", "cousins": "COUSIN",
            "daughter": "DAUGHTER", "daughters": "DAUGHTER",
            "enemy": "ENEMY", "enemies": "ENEMY", "foe": "ENEMY",
            "father": "FATHER", "dad": "FATHER", "daddy": "FATHER", "papa": "FATHER",
            "friend": "FRIEND", "friends": "FRIEND", "buddy": "FRIEND", "pal": "FRIEND",
            "grandfather": "GRANDFATHER", "grandpa": "GRANDFATHER", "granddad": "GRANDFATHER",
            "grandmother": "GRANDMOTHER", "grandma": "GRANDMOTHER", "granny": "GRANDMOTHER",
            "husband": "HUSBAND", "husbands": "HUSBAND",
            "mother": "MOTHER", "mom": "MOTHER", "mommy": "MOTHER", "mama": "MOTHER", "mum": "MOTHER",
            "neighbor": "NEIGHBOR", "neighbours": "NEIGHBOR", "neighbour": "NEIGHBOR",
            "relative": "RELATIVE", "relatives": "RELATIVE", "relation": "RELATIVE",
            "sister": "SISTER", "sisters": "SISTER", "sis": "SISTER",
            "son": "SON", "sons": "SON",
            "student": "STUDENT", "students": "STUDENT", "pupil": "STUDENT",
            "teacher": "TEACHER", "teachers": "TEACHER", "professor": "TEACHER", "instructor": "TEACHER",
            "uncle": "UNCLE", "uncles": "UNCLE",
            "wife": "WIFE", "wives": "WIFE",
            
            # Professions
            "doctor": "DOCTOR", "doctors": "DOCTOR", "physician": "DOCTOR", "dr": "DOCTOR",
            "driver": "DRIVER", "drivers": "DRIVER",
            "engineer": "ENGINEER", "engineers": "ENGINEER",
            "farmer": "FARMER", "farmers": "FARMER",
            "lawyer": "LAWYER", "lawyers": "LAWYER", "attorney": "LAWYER",
            "mechanic": "MECHANIC", "mechanics": "MECHANIC",
            "nurse": "NURSE", "nurses": "NURSE",
            "pilot": "PILOT", "pilots": "PILOT",
            "police": "POLICE", "policeman": "POLICE", "officer": "POLICE", "cop": "POLICE",
            "soldier": "SOLDIER", "soldiers": "SOLDIER", "army": "SOLDIER",
            
            # Transport
            "airplane": "AIRPLANE", "plane": "AIRPLANE", "aircraft": "AIRPLANE", "flight": "AIRPLANE",
            "ambulance": "AMBULANCE", "ambulances": "AMBULANCE",
            "bicycle": "BICYCLE", "bike": "BICYCLE", "cycle": "BICYCLE",
            "boat": "BOAT", "boats": "BOAT", "ship": "BOAT",
            "bus": "BUS", "buses": "BUS",
            "car": "CAR", "cars": "CAR", "vehicle": "CAR", "auto": "CAR",
            "motorcycle": "MOTORCYCLE", "motorbike": "MOTORCYCLE",
            "taxi": "TAXI", "taxis": "TAXI", "cab": "TAXI",
            "train": "TRAIN", "trains": "TRAIN", "railway": "TRAIN",
            "truck": "TRUCK", "trucks": "TRUCK", "lorry": "TRUCK",
            
            # Places & Objects
            "bathroom": "BATHROOM", "restroom": "BATHROOM", "toilet": "BATHROOM", "washroom": "BATHROOM",
            "bed": "BED", "beds": "BED",
            "book": "BOOK", "books": "BOOK",
            "bridge": "BRIDGE", "bridges": "BRIDGE",
            "chair": "CHAIR", "chairs": "CHAIR", "seat": "CHAIR",
            "door": "DOOR", "doors": "DOOR",
            "floor": "FLOOR", "floors": "FLOOR", "ground": "FLOOR",
            "flower": "FLOWER", "flowers": "FLOWER",
            "furniture": "FURNITURE",
            "grass": "GRASS", "lawn": "GRASS",
            "home": "HOUSE", "house": "HOUSE", "houses": "HOUSE",
            "kitchen": "KITCHEN", "kitchens": "KITCHEN",
            "money": "MONEY", "cash": "MONEY", "currency": "MONEY",
            "mountain": "MOUNTAIN", "mountains": "MOUNTAIN", "hill": "MOUNTAIN",
            "ocean": "OCEAN", "sea": "OCEAN",
            "paper": "PAPER", "papers": "PAPER",
            "pencil": "PENCIL", "pencils": "PENCIL", "pen": "PENCIL",
            "question": "QUESTION", "questions": "QUESTION", "ask": "QUESTION",
            "river": "RIVER", "rivers": "RIVER",
            "road": "ROAD", "roads": "ROAD", "street": "STREET", "streets": "STREET",
            "roof": "ROOF", "roofs": "ROOF",
            "school": "SCHOOL", "schools": "SCHOOL",
            "station": "STATION", "stations": "STATION",
            "table": "TABLE", "tables": "TABLE", "desk": "TABLE",
            "tree": "TREE", "trees": "TREE",
            "wall": "WALL", "walls": "WALL",
            "water": "WATER",
            "window": "WINDOW", "windows": "WINDOW",
            
            # Weather & Nature
            "cloud": "CLOUD", "clouds": "CLOUD", "cloudy": "CLOUD",
            "fire": "FIRE", "fires": "FIRE", "flame": "FIRE",
            "moon": "MOON",
            "rain": "RAIN", "raining": "RAIN", "rainy": "RAIN",
            "snow": "SNOW", "snowing": "SNOW", "snowy": "SNOW",
            "star": "STAR", "stars": "STAR",
            "sun": "SUN", "sunny": "SUN", "sunshine": "SUN",
            "wind": "WIND", "windy": "WIND", "breeze": "WIND",
            
            # Time
            "afternoon": "AFTERNOON", "afternoons": "AFTERNOON",
            "evening": "EVENING", "evenings": "EVENING",
            "morning": "MORNING", "mornings": "MORNING",
            "today": "TODAY",
            "tomorrow": "TOMORROW",
            "yesterday": "YESTERDAY",
            
            # Days of the Week
            "monday": "MONDAY", "mon": "MONDAY",
            "tuesday": "TUESDAY", "tue": "TUESDAY", "tues": "TUESDAY",
            "wednesday": "WEDNESDAY", "wed": "WEDNESDAY",
            "thursday": "THURSDAY", "thu": "THURSDAY", "thur": "THURSDAY", "thurs": "THURSDAY",
            "friday": "FRIDAY", "fri": "FRIDAY",
            
            # Numbers
            "one": "ONE", "1": "ONE",
            "two": "TWO", "2": "TWO",
            "three": "THREE", "3": "THREE",
            "four": "FOUR", "4": "FOUR",
            "five": "FIVE", "5": "FIVE",
            "ten": "TEN", "10": "TEN",
            "hundred": "HUNDRED", "100": "HUNDRED",
            "thousand": "THOUSAND", "1000": "THOUSAND",
            
            # Sizes & Qualities
            "age": "AGE", "aged": "AGE", "old": "AGE", "young": "AGE",
            "big": "BIG", "large": "BIG", "huge": "BIG", "giant": "BIG",
            "far": "FAR", "away": "FAR", "distant": "FAR",
            "price": "PRICE", "cost": "PRICE", "expensive": "PRICE", "cheap": "PRICE",
            "quick": "QUICK", "fast": "QUICK", "rapid": "QUICK", "speedy": "QUICK",
            "size": "SIZE",
            "slow": "SLOW", "slowly": "SLOW",
            "small": "SMALL", "little": "SMALL", "tiny": "SMALL",
            
            # Greetings & Common
            "false": "FALSE", "wrong": "FALSE", "incorrect": "FALSE",
            "true": "TRUE", "correct": "TRUE", "right": "TRUE",
            "goodbye": "GOOD-BYE", "bye": "GOOD-BYE", "farewell": "GOOD-BYE",
            "hello": "HELLO", "hi": "HELLO", "hey": "HELLO", "greetings": "HELLO",
            "here": "HERE",
            "there": "THERE",
            "thanks": "THANK-YOU", "thank": "THANK-YOU", "grateful": "THANK-YOU",
            "welcome": "WELCOME",
            
            # Stop words to skip (return None)
            "a": None, "an": None, "the": None,
            "is": None, "am": None, "are": None, "was": None, "were": None, "be": None, "been": None, "being": None,
            "has": None, "have": None, "had": None, "having": None,
            "do": None, "does": None, "did": None, "doing": None,
            "will": None, "would": None, "could": None, "should": None, "shall": None,
            "can": None, "may": None, "might": None, "must": None,
            "to": None, "of": None, "in": None, "on": None, "at": None, "by": None, "for": None,
            "with": None, "about": None, "into": None, "through": None, "during": None,
            "before": None, "after": None, "above": None, "below": None,
            "from": None, "up": None, "down": None, "out": None, "off": None,
            "over": None, "under": None, "again": None, "further": None,
            "then": None, "once": None, "very": None, "just": None, "also": None,
            "and": None, "but": None, "or": None, "if": None, "because": None,
            "as": None, "until": None, "while": None, "although": None,
            "this": None, "that": None, "these": None, "those": None,
            "what": None, "which": None, "who": None, "whom": None, "whose": None,
            "where": None, "when": None, "why": None, "how": None,
            "all": None, "each": None, "every": None, "both": None,
            "few": None, "more": None, "most": None, "other": None,
            "some": None, "such": None, "no": None, "nor": None, "not": None, "only": None,
            "own": None, "same": None, "so": None, "than": None, "too": None,
        }
        
        # Multi-word phrases (ordered by length, longest first)
        self.phrase_to_gloss = {
            "nice to meet you": "HELLO",
            "how are you": "HELLO",
            "good morning": "GOOD-MORNING",
            "good afternoon": "AFTERNOON",
            "good evening": "EVENING",
            "good night": "SLEEP",
            "thank you": "THANK-YOU",
            "thank you very much": "THANK-YOU",
            "thanks a lot": "THANK-YOU",
            "i love you": "ME LOVE YOU",
            "see you": "WATCH YOU",
            "wake up": "WAKE-UP",
            "brush teeth": "BRUSH-TEETH",
            "comb hair": "COMB-HAIR",
            "take a bath": "BATH",
            "take bath": "BATH",
            "go home": "GO HOUSE",
            "go to school": "GO SCHOOL",
            "go to work": "GO WORK",
        }
        
        # Create lookup sets for faster matching
        self.phrase_keys = sorted(self.phrase_to_gloss.keys(), key=len, reverse=True)
        self.word_keys = set(self.word_to_gloss.keys())
        self.available_signs = AVAILABLE_SIGNS
    
    def _advanced_tokenize(self, text: str) -> List[str]:
        """Use sentence-transformers tokenizer for better tokenization"""
        # Don't use advanced tokenization if text contains phrase markers
        if "__PHRASE_" in text:
            return text.split()
            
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
                # Handle multi-word gloss from phrase (e.g., "ME LOVE YOU")
                if " " in gloss:
                    glosses.extend(gloss.split())
                else:
                    glosses.append(gloss)
            elif word in self.word_to_gloss:
                gloss_value = self.word_to_gloss[word]
                # Skip stop words (None values)
                if gloss_value is not None:
                    glosses.append(gloss_value)
            else:
                # Unknown words - check if it matches an available sign
                clean_word = word.replace("__", "").strip().upper()
                if clean_word:
                    # Try to find a matching sign
                    if clean_word in self.available_signs:
                        glosses.append(clean_word)
                    elif clean_word.replace("-", " ") in self.available_signs:
                        glosses.append(clean_word.replace("-", " "))
                    else:
                        # Keep the word as-is for RAG fallback search
                        glosses.append(clean_word)
        
        return glosses
    
    def validate_gloss(self, gloss: str) -> bool:
        """Check if a gloss has a matching sign in our available signs set"""
        normalized = gloss.upper().strip()
        return normalized in self.available_signs
    
    def get_available_gloss(self, gloss: str) -> Optional[str]:
        """Get the matching available sign for a gloss, or None if not found"""
        normalized = gloss.upper().strip()
        if normalized in self.available_signs:
            return normalized
        # Try with hyphen variations
        hyphen_version = normalized.replace(" ", "-")
        if hyphen_version in self.available_signs:
            return hyphen_version
        space_version = normalized.replace("-", " ")
        if space_version in self.available_signs:
            return space_version
        return None
    
    def get_semantic_alternative(self, word: str) -> Optional[str]:
        """
        Find a semantic alternative for a word that has an available sign.
        Uses word relationships and synonyms to find the best matching sign.
        """
        normalized = word.upper().strip()
        
        # Semantic relationships: word -> best available sign
        semantic_map = {
            # Emotions - mapping to available signs only
            "CRY": "TIRED", "CRYING": "TIRED", "WEEP": "TIRED", "WEEPING": "TIRED", 
            "UPSET": "TIRED", "SAD": "TIRED", "SADNESS": "TIRED", "UNHAPPY": "TIRED",
            "LAUGH": "HAPPY", "LAUGHING": "HAPPY", "SMILE": "HAPPY", "SMILING": "HAPPY", 
            "JOY": "HAPPY", "JOYFUL": "HAPPY", "CHEERFUL": "HAPPY", "PLEASED": "HAPPY",
            "RAGE": "ANGRY", "FURIOUS": "ANGRY", "MAD": "ANGRY",
            "ANXIOUS": "NERVOUS", "WORRIED": "NERVOUS", "TENSE": "NERVOUS",
            "FRIGHTENED": "SCARED", "TERRIFIED": "SCARED", "ALARMED": "SCARED", "AFRAID": "SCARED",
            "PUZZLED": "CONFUSED", "BEWILDERED": "CONFUSED", "LOST": "CONFUSED",
            "SHY": "ASHAMED", "EMBARRASSED": "ASHAMED", "HUMILIATED": "ASHAMED",
            "UNWELL": "SICK", "ILL": "SICK", "DISEASED": "SICK",
            "SHOCKED": "SURPRISED", "AMAZED": "SURPRISED", "ASTONISHED": "SURPRISED",
            "EXHAUSTED": "TIRED", "WEARY": "TIRED", "FATIGUED": "TIRED", "SLEEPY": "TIRED",
            "PEACEFUL": "CALM", "RELAXED": "CALM", "SERENE": "CALM", "QUIET": "CALM",
            "DULL": "BORED", "UNINTERESTED": "BORED",
            "THRILLED": "EXCITED", "EAGER": "EXCITED", "ENTHUSIASTIC": "EXCITED",
            "FIT": "HEALTHY", "STRONG": "HEALTHY", "WELL": "HEALTHY",
            
            # Body parts
            "HEARING": "EARS", "LISTEN": "EARS",
            "SEEING": "EYES", "VISION": "EYES", "SIGHT": "EYES", "LOOK": "EYES",
            "SPEAKING": "MOUTH", "SPEAK": "MOUTH", "TALK": "MOUTH", "SAY": "MOUTH",
            "TASTING": "TONGUE", "TASTE": "TONGUE",
            "SMELLING": "NOSE", "SMELL": "NOSE",
            "TOUCHING": "HAND", "TOUCH": "HAND", "FEEL": "HAND",
            "POINTING": "FINGERS", "POINT": "FINGERS",
            "NODDING": "HEAD", "NOD": "HEAD",
            "BODY": "SHOULDER",  # General body reference
            
            # Actions
            "SPRINT": "RUN", "JOG": "RUN", "DASH": "RUN",
            "STROLL": "WALK", "WANDER": "WALK", "HIKE": "WALK",
            "DINE": "EAT", "CONSUME": "EAT", "FEAST": "EAT",
            "REST": "SLEEP", "NAP": "SLEEP", "SLUMBER": "SLEEP", "DOZE": "SLEEP",
            "OBSERVE": "WATCH", "VIEW": "WATCH", "GAZE": "WATCH", "SEE": "WATCH",
            "STARE": "WATCH", "GLANCE": "WATCH",
            "LABOR": "WORK", "TOIL": "WORK", "EMPLOY": "WORK",
            "EDUCATE": "LEARN", "STUDY": "LEARN", "PRACTICE": "LEARN",
            "ASSIST": "HELP", "AID": "HELP", "SUPPORT": "HELP",
            "DESIRE": "WANT", "WISH": "WANT", "CRAVE": "WANT",
            "REQUIRE": "NEED", "DEMAND": "NEED", "ESSENTIAL": "NEED",
            "ADORE": "LOVE", "CHERISH": "LOVE", "TREASURE": "LOVE",
            "ENJOY": "LIKE", "PREFER": "LIKE", "APPRECIATE": "LIKE",
            "UNDERSTAND": "KNOW", "REALIZE": "KNOW", "COMPREHEND": "KNOW",
            "BELIEVE": "THINK", "CONSIDER": "THINK", "REFLECT": "THINK",
            "ARRIVE": "COME", "APPROACH": "COME", "ENTER": "COME",
            "DEPART": "GO", "LEAVE": "GO", "EXIT": "GO",
            "PROVIDE": "GIVE", "OFFER": "GIVE", "DONATE": "GIVE",
            "GRAB": "TAKE", "SEIZE": "TAKE", "OBTAIN": "TAKE",
            "RESPOND": "ANSWER", "REPLY": "ANSWER",
            "INQUIRE": "QUESTION", "ASK": "QUESTION", "QUERY": "QUESTION",
            "CLEANSE": "WASH", "RINSE": "WASH", "SCRUB": "WASH",
            "JOURNEY": "TRAVEL", "VOYAGE": "TRAVEL", "TOUR": "TRAVEL",
            "PERFORM": "DANCE", "BALLET": "DANCE",
            "CHANT": "SING", "MELODY": "SING", "VOCAL": "SING",
            "INSCRIBE": "WRITE", "COMPOSE": "WRITE", "PEN": "WRITE",
            
            # Transportation
            "VEHICLE": "CAR", "AUTOMOBILE": "CAR", "SEDAN": "CAR",
            "PLANE": "AIRPLANE", "AIRCRAFT": "AIRPLANE", "JET": "AIRPLANE", "FLIGHT": "AIRPLANE",
            "SHIP": "BOAT", "VESSEL": "BOAT", "YACHT": "BOAT", "FERRY": "BOAT",
            "METRO": "TRAIN", "SUBWAY": "TRAIN", "RAILWAY": "TRAIN",
            "LORRY": "TRUCK", "VAN": "TRUCK",
            "CAB": "TAXI", "UBER": "TAXI",
            "BIKE": "BICYCLE", "CYCLE": "BICYCLE",
            "SCOOTER": "MOTORCYCLE",
            
            # People
            "CHILD": "SON", "KID": "SON", "CHILDREN": "SON",
            "PARENT": "FATHER",
            "SIBLING": "BROTHER",
            "SPOUSE": "HUSBAND",
            "PAL": "FRIEND", "BUDDY": "FRIEND", "COMPANION": "FRIEND",
            "FOE": "ENEMY", "RIVAL": "ENEMY", "OPPONENT": "ENEMY",
            "PUPIL": "STUDENT", "LEARNER": "STUDENT", "SCHOLAR": "STUDENT",
            "INSTRUCTOR": "TEACHER", "PROFESSOR": "TEACHER", "TUTOR": "TEACHER",
            "PHYSICIAN": "DOCTOR", "MEDIC": "DOCTOR", "DR": "DOCTOR",
            "COP": "POLICE", "OFFICER": "POLICE", "DETECTIVE": "POLICE",
            "WARRIOR": "SOLDIER", "TROOP": "SOLDIER", "MILITARY": "SOLDIER",
            "AVIATOR": "PILOT", "CAPTAIN": "PILOT",
            "CARETAKER": "NURSE",
            "ATTORNEY": "LAWYER", "ADVOCATE": "LAWYER",
            
            # Places and things
            "RESIDENCE": "HOUSE", "HOME": "HOUSE", "DWELLING": "HOUSE", "APARTMENT": "HOUSE",
            "CLASSROOM": "SCHOOL", "ACADEMY": "SCHOOL", "INSTITUTION": "SCHOOL",
            "RESTROOM": "BATHROOM", "TOILET": "BATHROOM", "WASHROOM": "BATHROOM", "LOO": "BATHROOM",
            "COOKROOM": "KITCHEN",
            "CURRENCY": "MONEY", "CASH": "MONEY", "DOLLAR": "MONEY", "RUPEE": "MONEY",
            "TEXT": "BOOK", "NOVEL": "BOOK", "MANUAL": "BOOK",
            "DESK": "TABLE",
            "SOFA": "CHAIR", "SEAT": "CHAIR", "COUCH": "CHAIR",
            "GATE": "DOOR", "ENTRANCE": "DOOR",
            "PANE": "WINDOW",
            "BLOSSOM": "FLOWER", "ROSE": "FLOWER", "PETAL": "FLOWER",
            "BUSH": "TREE", "PLANT": "TREE", "SHRUB": "TREE",
            "LAWN": "GRASS", "MEADOW": "GRASS",
            "PEAK": "MOUNTAIN", "HILL": "MOUNTAIN", "SUMMIT": "MOUNTAIN",
            "SEA": "OCEAN", "LAKE": "OCEAN",
            "STREAM": "RIVER", "CREEK": "RIVER",
            "HIGHWAY": "ROAD", "PATH": "ROAD", "LANE": "ROAD",
            
            # Weather and nature
            "SUNNY": "SUN", "SUNSHINE": "SUN", "DAYLIGHT": "SUN",
            "LUNAR": "MOON", "MOONLIGHT": "MOON",
            "RAINING": "RAIN", "RAINY": "RAIN", "SHOWER": "RAIN",
            "SNOWING": "SNOW", "SNOWY": "SNOW", "BLIZZARD": "SNOW",
            "WINDY": "WIND", "BREEZE": "WIND", "GUST": "WIND",
            "CLOUDY": "CLOUD", "OVERCAST": "CLOUD",
            "FLAME": "FIRE", "BLAZE": "FIRE", "BURN": "FIRE",
            
            # Qualities
            "LARGE": "BIG", "HUGE": "BIG", "GIANT": "BIG", "ENORMOUS": "BIG", "MASSIVE": "BIG",
            "TINY": "SMALL", "LITTLE": "SMALL", "MINIATURE": "SMALL",
            "RAPID": "QUICK", "FAST": "QUICK", "SWIFT": "QUICK", "SPEEDY": "QUICK",
            "SLUGGISH": "SLOW", "GRADUAL": "SLOW",
            "DISTANT": "FAR", "REMOTE": "FAR", "AWAY": "FAR",
            "ELDERLY": "AGE", "OLD": "AGE", "AGED": "AGE", "YOUNG": "AGE",
            "COST": "PRICE", "EXPENSIVE": "PRICE", "CHEAP": "PRICE", "VALUE": "PRICE",
            "CORRECT": "TRUE", "RIGHT": "TRUE", "ACCURATE": "TRUE",
            "INCORRECT": "FALSE", "WRONG": "FALSE", "MISTAKEN": "FALSE",
            "FIT": "HEALTHY", "WELLNESS": "HEALTHY",
        }
        
        if normalized in semantic_map:
            alternative = semantic_map[normalized]
            if alternative in self.available_signs:
                return alternative
        
        return None
    
    def convert_with_fallback(self, text: str) -> List[Dict[str, str]]:
        """
        Convert text to glosses with fallback alternatives for unavailable signs.
        
        Returns list of dicts with 'gloss', 'original_word', and 'is_fallback' keys.
        """
        glosses = self.convert_to_gloss(text)
        result = []
        
        for gloss in glosses:
            if gloss in self.available_signs:
                result.append({
                    "gloss": gloss,
                    "original_word": gloss,
                    "is_fallback": False
                })
            else:
                # Try to find alternative
                alternative = self.get_semantic_alternative(gloss)
                if alternative:
                    result.append({
                        "gloss": alternative,
                        "original_word": gloss,
                        "is_fallback": True
                    })
                else:
                    # Keep original even if not found
                    result.append({
                        "gloss": gloss,
                        "original_word": gloss,
                        "is_fallback": False
                    })
        
        return result
    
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
    
    def get_coverage_stats(self, text: str) -> Dict[str, any]:
        """
        Get statistics about how well the text can be converted to available signs.
        """
        glosses = self.convert_to_gloss(text)
        available_count = sum(1 for g in glosses if g in self.available_signs)
        
        fallback_possible = 0
        for g in glosses:
            if g not in self.available_signs:
                alt = self.get_semantic_alternative(g)
                if alt:
                    fallback_possible += 1
        
        return {
            "total_glosses": len(glosses),
            "directly_available": available_count,
            "fallback_possible": fallback_possible,
            "coverage_percentage": (available_count / len(glosses) * 100) if glosses else 0,
            "potential_coverage": ((available_count + fallback_possible) / len(glosses) * 100) if glosses else 0,
        }


# Global instance
_converter = None

def get_text_to_gloss_converter() -> TextToGlossConverter:
    """Get or create global converter instance"""
    global _converter
    if _converter is None:
        _converter = TextToGlossConverter()
    return _converter
