# 📖 Usage Guide - Sign Language RAG Model

## 🚀 Getting Started

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Initialize Database (First Time Only)

```bash
python initialize_data.py
```

This will populate the vector database with 45+ sample Indian Sign Language (ISL) signs.

### Step 3: Choose Your Interface

#### Option A: Web Interface (Recommended)

```bash
streamlit run app.py
```

Open your browser to `http://localhost:8501`

#### Option B: Quick Start Demo

```bash
python quick_start.py
```

Interactive command-line demo with example searches.

#### Option C: Run Tests

```bash
python test_rag.py
```

Verify all components are working correctly.

## 🖥️ Using the Web Interface

### Search Tab

1. **Enter Text**: Type natural language like "Thank you to all"
2. **View Glosses**: See the automatic text-to-gloss conversion
3. **Results**: Browse found sign illustrations
4. **Fallbacks**: Get AI explanations for missing signs

#### Example Searches

```
"Thank you to all" → ALL THANK-YOU
"Hello how are you" → HELLO HOW YOU
"I love my family" → I LOVE MY FAMILY
"Good morning" → GOOD-MORNING
"My mother and father" → MY MOTHER AND FATHER
```

### Browse Tab

- View all signs in the database
- Filter by language (ISL, ASL, BSL)
- See sign details and illustrations

### Sidebar Features

#### Settings
- **Sign Language**: Choose target language
- **Results per gloss**: How many matches to show (1-5)
- **Similarity threshold**: Minimum match quality (0.0-1.0)

#### Add New Signs
1. Click "➕ Add New Sign" in sidebar
2. Fill in:
   - Gloss (e.g., "HELLO")
   - Illustration URL or path
   - Language
   - Type (image/gif/video/svg)
   - Handshape (optional)
   - Motion (optional)
   - Description (optional)
3. Click "Add Sign"

## 🐍 Using the Python API

### Basic Search

```python
from rag_engine import get_rag_engine

# Initialize
rag = get_rag_engine()

# Search for signs
result = rag.retrieve_signs("Thank you to all")

# Access results
print(f"Input: {result['input_text']}")
print(f"Glosses: {result['gloss_string']}")
print(f"Found: {result['found_count']} signs")

# Iterate through found signs
for sign in result['found_signs']:
    print(f"Sign: {sign['gloss']}")
    print(f"Match: {sign['similarity']:.2%}")
    print(f"URL: {sign['illustration_url']}")
```

### Search Single Gloss

```python
# Search for a specific gloss directly
result = rag.retrieve_single_gloss("THANK-YOU", language="ISL")

if result['found']:
    for match in result['matches']:
        print(f"{match['gloss']} - {match['similarity']:.2%}")
else:
    print(f"Fallback: {result['fallback']['explanation']}")
```

### Add Signs Programmatically

```python
# Single sign
sign_data = {
    "gloss": "NAMASTE",
    "language": "ISL",
    "illustration_url": "https://example.com/namaste.png",
    "type": "image",
    "handshape": "prayer-hands",
    "motion": "chest-level",
    "description": "Traditional Indian greeting"
}

sign_id = rag.add_sign_to_database(sign_data)
print(f"Added: {sign_id}")

# Batch add
signs = [
    {"gloss": "SIGN1", "language": "ISL", "illustration_url": "url1", ...},
    {"gloss": "SIGN2", "language": "ISL", "illustration_url": "url2", ...},
]

ids = rag.add_signs_batch(signs)
print(f"Added {len(ids)} signs")
```

### Text-to-Gloss Conversion

```python
from text_to_gloss import get_text_to_gloss_converter

converter = get_text_to_gloss_converter()

# Convert text to glosses
text = "Hello my friend"
glosses = converter.convert_to_gloss(text)
print(glosses)  # ['HELLO', 'MY', 'FRIEND']

# Get gloss string
gloss_string = converter.get_gloss_string(text)
print(gloss_string)  # "HELLO MY FRIEND"

# Add custom mapping
converter.add_custom_mapping("namaste", "NAMASTE")
```

### Vector Search

```python
from vector_store import get_vector_store

store = get_vector_store()

# Search
results = store.search("HELLO", top_k=5, language="ISL")

for result in results:
    print(f"{result['gloss']} - Similarity: {result['similarity']:.3f}")

# Get by exact gloss
sign = store.get_sign_by_gloss("THANK-YOU", language="ISL")
if sign:
    print(f"Found: {sign['gloss']}")

# Database info
print(f"Total signs: {store.get_count()}")
all_signs = store.list_all_signs()
```

### Database Statistics

```python
# Get comprehensive stats
stats = rag.get_database_stats()

print(f"Total signs: {stats['total_signs']}")
print(f"Languages: {stats['languages']}")
print(f"Sample glosses: {stats['glosses'][:10]}")

# List all available glosses
glosses = rag.list_all_glosses()
for gloss in glosses:
    print(gloss)
```

## ⚙️ Configuration

Edit `config.py` to customize behavior:

```python
# Embedding Model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Vector Database
CHROMA_PERSIST_DIR = "./chroma_db"
COLLECTION_NAME = "sign_language_collection"

# Languages
DEFAULT_LANGUAGE = "ISL"
SUPPORTED_LANGUAGES = ["ISL", "ASL", "BSL"]

# Search Settings
TOP_K_RESULTS = 3
SIMILARITY_THRESHOLD = 0.6

# LLM Settings (Optional)
LLM_MODEL = "gemini-1.5-flash"
LLM_TEMPERATURE = 0.3
```

## 🔑 Optional: Gemini API Setup

For LLM fallback functionality:

1. Create a `.env` file:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

2. The system will automatically use Gemini for explaining missing signs

Without Gemini API:
- System still works fully
- Missing signs get basic fallback responses
- No external API calls needed

## 📊 Understanding Results

### Similarity Scores

- **1.0**: Perfect match
- **0.8-0.99**: Very high similarity
- **0.6-0.79**: Good similarity (default threshold)
- **< 0.6**: Low similarity (usually filtered out)

### Gloss Notation

- **SINGLE-WORD**: One word = one gloss
- **MULTI-WORD**: Hyphenated = single sign concept
- **FINGERSPELLING**: Individual letters (not implemented yet)

### Result Structure

```python
{
    'input_text': 'Thank you to all',
    'glosses': ['ALL', 'THANK-YOU'],
    'gloss_string': 'ALL THANK-YOU',
    'language': 'ISL',
    'found_signs': [
        {
            'query_gloss': 'ALL',
            'matched': True,
            'gloss': 'ALL',
            'language': 'ISL',
            'illustration_url': '...',
            'similarity': 0.95,
            'handshape': '...',
            'motion': '...',
            'description': '...'
        }
    ],
    'missing_signs': [
        {
            'query_gloss': 'UNKNOWN',
            'matched': False,
            'found': False,
            'explanation': '...',
            'alternatives': ['...'],
            'source': 'LLM'
        }
    ],
    'total_glosses': 2,
    'found_count': 1,
    'missing_count': 1
}
```

## 🎯 Common Use Cases

### Use Case 1: Learning Tool

```python
# Student wants to learn signs for a sentence
rag = get_rag_engine()
result = rag.retrieve_signs("I want to learn sign language")

for sign in result['found_signs']:
    print(f"Learn: {sign['gloss']}")
    print(f"How: {sign['description']}")
    print(f"Visual: {sign['illustration_url']}")
```

### Use Case 2: Communication Assistant

```python
# Convert message to signs for deaf person
message = "Hello, how are you today?"
result = rag.retrieve_signs(message)

# Display illustrations for each sign
for sign in result['found_signs']:
    display_image(sign['illustration_url'])
```

### Use Case 3: Sign Dictionary

```python
# Browse all signs starting with 'H'
all_signs = rag.vector_store.list_all_signs()
h_signs = [s for s in all_signs if s['gloss'].startswith('H')]

for sign in h_signs:
    print(f"{sign['gloss']}: {sign['description']}")
```

### Use Case 4: Custom Sign Database

```python
# Build custom ASL database
asl_signs = [
    {"gloss": "ASL-SIGN-1", "language": "ASL", ...},
    {"gloss": "ASL-SIGN-2", "language": "ASL", ...},
]

rag.add_signs_batch(asl_signs)

# Search only ASL
result = rag.retrieve_signs("hello", language="ASL")
```

## 🐛 Troubleshooting

### Database Empty

```bash
# If you see "Database is empty"
python initialize_data.py
```

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### ChromaDB Issues

```bash
# Clear and reinitialize database
rm -rf chroma_db/
python initialize_data.py
```

### Low Similarity Scores

- Adjust `SIMILARITY_THRESHOLD` in config.py
- Or change in web UI sidebar

### Missing Signs

- Add them using the web interface sidebar
- Or use `rag.add_sign_to_database()`
- LLM will provide fallback explanations

## 📚 Learn More

- **README.md**: Project overview and features
- **config.py**: All configuration options
- **test_rag.py**: Example usage patterns
- **initialize_data.py**: Sample sign data structure

## 💡 Tips

1. **Start Simple**: Try basic searches before complex sentences
2. **Browse First**: Check Browse tab to see available signs
3. **Add Custom Signs**: Build your own sign dictionary
4. **Adjust Threshold**: Lower for more results, higher for precision
5. **Use Fallbacks**: LLM explanations help when signs are missing

---

**Happy Signing! 🤟**


