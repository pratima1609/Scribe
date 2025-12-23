"""
Configuration for Sign Language RAG Model
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Embedding Model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Vector Database Settings
CHROMA_PERSIST_DIR = str(BASE_DIR / "chroma_db")
COLLECTION_NAME = "sign_language_collection"

# Sign Language Settings
DEFAULT_LANGUAGE = "ISL"  # Indian Sign Language
SUPPORTED_LANGUAGES = ["ISL", "ASL", "BSL"]

# LLM Settings
LLM_MODEL = "gemini-1.5-flash"
LLM_TEMPERATURE = 0.3
MAX_TOKENS = 500

# Search Settings - Lower threshold for better matching
TOP_K_RESULTS = 3
SIMILARITY_THRESHOLD = 0.45  # Lowered from 0.6 for more flexible matching

# Paths
DATA_DIR = str(BASE_DIR / "data")
ILLUSTRATIONS_DIR = str(BASE_DIR / "data" / "illustrations")

# ISL Signs Directory (main source of sign images)
ISL_SIGNS_DIR = str(BASE_DIR.parent / "ISL word signs")


