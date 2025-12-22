# ⚡ Quick Start Guide

Get your Sign Language RAG Model running in 3 minutes!

## 🚀 Three-Step Setup

### Step 1: Install Dependencies (1 min)

```bash
pip install -r requirements.txt
```

**What this installs:**
- ChromaDB (vector database)
- Sentence Transformers (embeddings)
- Streamlit (web interface)
- Gemini (optional LLM)

### Step 2: Initialize Database (30 sec)

```bash
python initialize_data.py
```

**What this does:**
- Creates vector database
- Adds 45+ sample ISL signs
- Generates embeddings
- Ready to search!

### Step 3: Launch Web Interface (10 sec)

```bash
streamlit run app.py
```

**Then open:** http://localhost:8501

## ✅ That's It!

You're now ready to convert text to sign language!

---

## 🎯 Try These First

### In the Web Interface:

1. **Search Tab** → Enter: `"Thank you to all"`
   - See glosses: `ALL THANK-YOU`
   - View sign illustrations

2. **Browse Tab** → See all 45+ signs
   - Filter by language
   - View details

3. **Sidebar** → Add a new sign
   - Create custom entries
   - Expand your database

---

## 💡 Example Searches

```
"Thank you to all"          → ALL THANK-YOU
"Hello how are you"         → HELLO HOW YOU  
"I love my family"          → I LOVE MY FAMILY
"Good morning"              → GOOD-MORNING
"My mother and father"      → MY MOTHER AND FATHER
"I want to eat"             → I WANT EAT
"Where is the water"        → WHERE WATER
```

---

## 🐍 Python API Quick Start

```python
from rag_engine import get_rag_engine

# Initialize
rag = get_rag_engine()

# Search
result = rag.retrieve_signs("Thank you")

# Print results
print(f"Found {result['found_count']} signs:")
for sign in result['found_signs']:
    print(f"  - {sign['gloss']}: {sign['illustration_url']}")
```

---

## 🧪 Verify Installation

```bash
python test_rag.py
```

Should see: ✅ ALL TESTS PASSED!

---

## 🎓 What You Can Do

### ✅ Convert text to sign language
```
"Hello" → HELLO sign illustration
```

### ✅ Learn sign language
Browse all signs with descriptions

### ✅ Build custom dictionaries
Add your own signs easily

### ✅ Get AI help
Missing signs? LLM explains them

### ✅ Support multiple languages
ISL, ASL, BSL ready

---

## 🔧 Optional: Gemini Setup

Want AI-powered explanations for missing signs?

1. Get API key: https://ai.google.dev/
2. Create `.env` file:
```bash
GEMINI_API_KEY=your-key-here
```
3. Restart app

**Note:** System works fine without this!

---

## 📁 Project Files

```
app.py              ← Web interface (run this!)
rag_engine.py       ← Main logic
initialize_data.py  ← Setup database
test_rag.py         ← Run tests
config.py           ← Settings
```

---

## 🐛 Troubleshooting

### Problem: "Database is empty"
**Solution:**
```bash
python initialize_data.py
```

### Problem: Import errors
**Solution:**
```bash
pip install -r requirements.txt --upgrade
```

### Problem: Port already in use
**Solution:**
```bash
streamlit run app.py --server.port 8502
```

### Problem: ChromaDB error
**Solution:**
```bash
rm -rf chroma_db/
python initialize_data.py
```

---

## 📚 Next Steps

### 🌐 Use the Web UI
```bash
streamlit run app.py
```

### 🎮 Try Interactive Demo
```bash
python quick_start.py
```

### 📖 Read Full Docs
- `README.md` - Overview
- `USAGE_GUIDE.md` - Detailed guide
- `PROJECT_SUMMARY.md` - Technical details

### ➕ Add More Signs
Use sidebar in web UI or:
```python
from rag_engine import get_rag_engine

rag = get_rag_engine()
rag.add_sign_to_database({
    "gloss": "NEW-SIGN",
    "language": "ISL",
    "illustration_url": "path/to/image.png",
    "type": "image"
})
```

---

## 💻 Command Cheatsheet

```bash
# Setup
pip install -r requirements.txt
python initialize_data.py

# Run
streamlit run app.py          # Web UI
python quick_start.py         # Demo
python test_rag.py            # Tests

# Reset
rm -rf chroma_db/             # Clear database
python initialize_data.py     # Re-initialize
```

---

## 🎯 Usage Tips

1. **Start simple**: Try "Hello" or "Thank you" first
2. **Explore glosses**: See how text converts to glosses
3. **Browse database**: Check what signs are available
4. **Adjust threshold**: Use sidebar slider for more/fewer results
5. **Add custom signs**: Build your personal dictionary

---

## 📊 What's Included

✅ 45+ ISL signs pre-loaded  
✅ Text-to-gloss conversion  
✅ Vector similarity search  
✅ Web interface  
✅ LLM fallback  
✅ Multi-language support  
✅ Full documentation  

---

## 🤟 Ready to Sign!

Your Sign Language RAG Model is ready. Start with:

```bash
streamlit run app.py
```

Then search: **"Thank you to all"**

---

**Questions?** Check:
- `USAGE_GUIDE.md` for details
- `README.md` for overview
- `test_rag.py` for examples

**Happy Signing! 🤟**


