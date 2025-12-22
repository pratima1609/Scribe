# 🤟 Sign Language RAG Model

A **Retrieval-Augmented Generation (RAG)** system for sign language illustration retrieval. Convert natural language text into sign language representations using vector search and AI assistance.

## 🎯 Features

- **Text-to-Gloss Conversion**: Automatically converts natural language to sign language glosses
- **Vector Search**: Fast semantic search for sign illustrations using embeddings
- **Multi-Language Support**: Supports ISL (Indian Sign Language), ASL, and BSL
- **LLM Fallback**: AI-powered explanations when signs aren't in the database
- **Web Interface**: Beautiful Streamlit interface for easy interaction
- **Extensible Database**: Easy to add new signs and illustrations

## 🔄 How It Works

```
User Text
   ↓
Text → Gloss Conversion
   ↓
Generate Embeddings
   ↓
Vector Search in Database
   ↓
Found? → Display Sign Illustration
   ↓
Not Found? → LLM Provides Explanation
```

### Example

**Input:** "Thank you to all"

**Step 1 - Text → Gloss:**
```
ALL THANK-YOU
```

**Step 2 - Vector Search:**
- Query: `embed("ALL")` → Search → Match: `ALL` ✅
- Query: `embed("THANK-YOU")` → Search → Match: `THANK-YOU` ✅

**Step 3 - Display Results:**
- Show illustration for `ALL`
- Show illustration for `THANK-YOU`

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download this repository
cd RagModel

# Install dependencies
pip install -r requirements.txt
```

### 2. (Optional) Set up Gemini API

For LLM fallback functionality, create a `.env` file:

```bash
GEMINI_API_KEY=your_api_key_here
```

### 3. Initialize Database

```bash
python initialize_data.py
```

This will populate the database with 45+ sample ISL signs.

### 4. Run the Application

```bash
streamlit run app.py
```

The web interface will open at `http://localhost:8501`

## 📊 Data Structure

Each sign in the database contains:

```json
{
  "gloss": "THANK-YOU",
  "language": "ISL",
  "illustration_url": "path/to/illustration.png",
  "type": "image",
  "handshape": "flat-palm",
  "motion": "chin-forward",
  "description": "Touch fingers to chin and move forward"
}
```

### Supported Illustration Types

- **Static images**: PNG, JPG, SVG
- **GIFs**: Animated sign demonstrations
- **Videos**: MP4 sign videos
- **URLs**: External hosted illustrations

## 🛠️ Technology Stack

- **Vector Database**: ChromaDB
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **LLM**: Gemini (optional)
- **Web Framework**: Streamlit
- **Python**: 3.8+

## 📁 Project Structure

```
RagModel/
├── app.py                  # Streamlit web interface
├── rag_engine.py           # Main RAG orchestration
├── vector_store.py         # ChromaDB vector database
├── embeddings.py           # Embedding generation
├── text_to_gloss.py        # Text-to-gloss conversion
├── llm_fallback.py         # LLM fallback logic
├── config.py               # Configuration settings
├── initialize_data.py      # Database initialization
├── requirements.txt        # Python dependencies
├── README.md               # This file
└── chroma_db/             # Vector database storage (auto-created)
```

## 💡 Usage Examples

### Web Interface

1. **Search for Signs**
   - Enter: "Hello how are you"
   - Get: Illustrations for HELLO, HOW, YOU

2. **Browse Database**
   - View all available signs
   - Filter by language

3. **Add New Signs**
   - Use sidebar to add custom signs
   - Include gloss, illustration URL, and metadata

### Python API

```python
from rag_engine import get_rag_engine

# Initialize
rag = get_rag_engine()

# Search for signs
result = rag.retrieve_signs("Thank you to all")

# Add a new sign
rag.add_sign_to_database({
    "gloss": "NEW-SIGN",
    "language": "ISL",
    "illustration_url": "path/to/image.png",
    "type": "image",
    "handshape": "flat-hand",
    "motion": "forward",
    "description": "Description of the sign"
})
```

## 🎓 Sign Language Glosses

Glosses are standardized notation for sign language:

- **HELLO** - greeting sign
- **THANK-YOU** - gratitude expression
- **I-LOVE-YOU** - affection expression
- **HOW-ARE-YOU** - question phrase

Multi-word concepts are hyphenated to represent a single sign.

## 🔧 Configuration

Edit `config.py` to customize:

```python
# Embedding model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Search settings
TOP_K_RESULTS = 3
SIMILARITY_THRESHOLD = 0.6

# Supported languages
SUPPORTED_LANGUAGES = ["ISL", "ASL", "BSL"]
DEFAULT_LANGUAGE = "ISL"
```

## 📈 Extending the System

### Add More Signs

```python
from rag_engine import get_rag_engine

signs = [
    {
        "gloss": "NEW-SIGN-1",
        "language": "ISL",
        "illustration_url": "url_or_path",
        "type": "image",
        # ... other metadata
    },
    # ... more signs
]

rag = get_rag_engine()
rag.add_signs_batch(signs)
```

### Add Custom Text-to-Gloss Mappings

```python
from text_to_gloss import get_text_to_gloss_converter

converter = get_text_to_gloss_converter()
converter.add_custom_mapping("namaste", "NAMASTE")
```

## 🎨 Use Cases

1. **Sign Language Learning**: Help students learn signs for specific words
2. **Communication Tools**: Assist in deaf-hearing communication
3. **Educational Content**: Generate sign language teaching materials
4. **Accessibility**: Make digital content more accessible
5. **Documentation**: Build comprehensive sign language dictionaries

## 🔍 How Vector Search Works

1. **Text Input**: User enters natural language
2. **Embedding**: Convert glosses to dense vectors (384 dimensions)
3. **Similarity Search**: Find closest matching signs using cosine similarity
4. **Ranking**: Return top-k most similar signs
5. **Threshold**: Filter results by similarity score

## 🤖 LLM Fallback

When a sign isn't found in the database:

1. Query the LLM with the missing gloss
2. Get explanation of how the sign might be performed
3. Receive suggestions for alternative signs
4. Get handshape and motion information

Example fallback response:
```json
{
  "gloss": "MISSING-SIGN",
  "found": false,
  "explanation": "This sign is not in our database...",
  "alternatives": ["SIMILAR-1", "SIMILAR-2"],
  "handshape_info": "May use flat handshape..."
}
```

## 📝 Sample Data

The system comes with 45+ pre-loaded ISL signs including:

- **Greetings**: HELLO, GOODBYE, GOOD-MORNING
- **Gratitude**: THANK-YOU, WELCOME
- **Pronouns**: I, YOU, WE, THEY
- **Verbs**: LOVE, LIKE, WANT, HELP, EAT, DRINK
- **Family**: MOTHER, FATHER, FAMILY
- **Questions**: WHAT, WHERE, WHEN, WHO, HOW
- **Emotions**: HAPPY, SAD, ANGRY
- **Time**: TODAY, TOMORROW, YESTERDAY
- **Numbers**: ONE, TWO, THREE...

## 🚧 Future Enhancements

- [ ] Add video/GIF support for animated signs
- [ ] Implement sign recording functionality
- [ ] Add more sign languages (JSL, DGS, etc.)
- [ ] Build mobile app version
- [ ] Add user authentication and personal dictionaries
- [ ] Implement sign-to-text (reverse lookup)
- [ ] Add fingerspelling support
- [ ] Create API endpoints for integration

## 🤝 Contributing

To contribute:

1. Add more sign data to `initialize_data.py`
2. Improve text-to-gloss conversion rules
3. Enhance the UI/UX
4. Add support for more sign languages
5. Improve LLM prompts for better fallback responses

## 📄 License

This project is for educational purposes. Sign language data should be used respectfully and with proper attribution to the deaf community.

## 🙏 Acknowledgments

- Sign language communities for their invaluable linguistic contributions
- Sentence Transformers for embedding models
- ChromaDB for vector database
- Streamlit for the web framework

## 📞 Support

For issues or questions:
- Check existing signs in the Browse tab
- Review the configuration in `config.py`
- Ensure all dependencies are installed
- Check terminal output for error messages

---

**Made with ❤️ for the sign language community**

🤟 Happy Signing! 🤟


