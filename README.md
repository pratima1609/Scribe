<div align="center">

# 🖐️ Scribe

### *Breaking Barriers, Building Bridges*

**An AI-powered Speech-to-Sign Language Translation Platform**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://typescriptlang.org)

[Features](#-features) • [Demo](#-demo) • [Installation](#-installation) • [Usage](#-usage) • [API](#-api-reference) • [Contributing](#-contributing)

---

</div>

## 🌟 About The Project

**Scribe** is a revolutionary accessibility tool designed to bridge the communication gap between hearing and deaf/hard-of-hearing communities. By leveraging cutting-edge AI technologies, Scribe converts spoken language and text into **Indian Sign Language (ISL)** visual representations in real-time.

> *"Communication is a human right. Scribe makes it accessible to everyone."*

### 🎯 The Problem We're Solving

Over **70 million deaf people** worldwide use sign language as their primary means of communication. Yet, there's a significant lack of tools that can:
- Convert natural speech to sign language instantly
- Support regional sign languages like ISL
- Provide accurate, context-aware translations
- Be accessible and easy to use

**Scribe addresses all of these challenges.**

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🎤 Speech Recognition
Real-time audio transcription powered by **OpenAI Whisper**. Supports multiple accents and noisy environments with high accuracy.

### 🔤 Text-to-Sign Conversion
Advanced NLP pipeline converts natural language into sign language glosses, then retrieves matching ISL illustrations.

### 🌐 Multi-Language Support
Seamlessly handles **English** and **Hindi** input with automatic language detection and translation.

</td>
<td width="50%">

### 🔊 Text-to-Speech
Natural voice synthesis using **Piper TTS** for bidirectional communication. Supports multiple voices and languages.

### 🤖 RAG-Powered Intelligence
Semantic search using vector embeddings ensures accurate sign matching, even for complex phrases.

### 💡 Smart Fallback
When a sign isn't in the database, AI provides detailed explanations and alternative representations.

</td>
</tr>
</table>

---

## 🎬 Demo

<div align="center">

### How It Works

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│    🎤 "Hello, how are you?"                                     │
│         │                                                       │
│         ▼                                                       │
│    ┌─────────────┐                                              │
│    │   Whisper   │  Speech Recognition                          │
│    └──────┬──────┘                                              │
│           │                                                     │
│           ▼                                                     │
│    ┌─────────────┐                                              │
│    │ Text-Gloss  │  "HELLO HOW YOU"                             │
│    └──────┬──────┘                                              │
│           │                                                     │
│           ▼                                                     │
│    ┌─────────────┐                                              │
│    │  RAG Engine │  Vector Search                               │
│    └──────┬──────┘                                              │
│           │                                                     │
│           ▼                                                     │
│    🤟 [HELLO] [HOW] [YOU]  →  Sign Illustrations                │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

</div>

---

## 🏗️ Architecture

<div align="center">

```
                              ┌──────────────────────────────────┐
                              │         🌐 FRONTEND              │
                              │    React + TypeScript + Vite     │
                              │      Tailwind CSS + shadcn/ui    │
                              └───────────────┬──────────────────┘
                                              │
                                              │ REST API
                                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              🚀 BACKEND (FastAPI)                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │   Whisper   │  │  Translate  │  │  Piper TTS  │  │   Pipeline  │        │
│  │   Service   │  │   Service   │  │   Service   │  │   Manager   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘  └──────┬──────┘        │
└────────────────────────────────────────────────────────────┼────────────────┘
                                                             │
                              ┌───────────────────────────────┘
                              │
                              ▼
          ┌──────────────────────────────────────────────────────┐
          │                  🧠 RAG MODEL                        │
          │  ┌──────────────┐  ┌──────────────┐  ┌────────────┐  │
          │  │ Text-to-Gloss│  │ Vector Store │  │ LLM Fallback│ │
          │  │  Converter   │  │  (ChromaDB)  │  │  (Gemini)  │  │
          │  └──────────────┘  └──────────────┘  └────────────┘  │
          └──────────────────────────┬───────────────────────────┘
                                     │
                                     ▼
                    ┌────────────────────────────────┐
                    │      📚 ISL SIGNS DATABASE     │
                    │    500+ Sign Illustrations     │
                    └────────────────────────────────┘
```

</div>

---

## 📁 Project Structure

```
Scribe/
│
├── 🎨 frontend/                    # React + TypeScript Frontend
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Landing.tsx         # 🏠 Home page
│   │   │   ├── Translation.tsx     # 🔄 Main translation interface
│   │   │   ├── Speak.tsx           # 🎤 Voice input mode
│   │   │   └── Emergency.tsx       # 🚨 Quick emergency phrases
│   │   ├── components/
│   │   │   ├── SignDisplay.tsx     # 🤟 Sign visualization
│   │   │   ├── TranscriptionCard.tsx
│   │   │   └── ui/                 # shadcn/ui components
│   │   ├── contexts/
│   │   │   └── LanguageContext.tsx # 🌐 i18n provider
│   │   └── hooks/                  # Custom React hooks
│   ├── package.json
│   └── vite.config.ts
│
├── ⚙️ backend/                     # FastAPI Backend Server
│   ├── app.py                      # 🚀 Main application & routes
│   ├── pipeline.py                 # 🔧 Sign language pipeline
│   ├── services/
│   │   ├── speech.py               # 🎤 Whisper transcription
│   │   ├── translation.py          # 🌐 Language translation
│   │   ├── tts_piper.py            # 🔊 Text-to-speech
│   │   └── google_translate.py     # 🌍 Google Translate API
│   ├── voices/                     # 🎵 Piper TTS voice models
│   │   ├── en_US-amy-low.onnx
│   │   └── hi_IN-rohan-medium.onnx
│   └── requirements.txt
│
├── 🧠 rag-model/                   # RAG Engine for Sign Retrieval
│   ├── rag_engine.py               # 🔍 Main RAG interface
│   ├── text_to_gloss.py            # 📝 NLP text processing
│   ├── vector_store.py             # 📊 ChromaDB operations
│   ├── embeddings.py               # 🧮 Sentence embeddings
│   ├── llm_fallback.py             # 🤖 Gemini integration
│   └── chroma_db/                  # 💾 Vector database
│
└── 🤟 ISL word signs/              # Sign illustration assets
    ├── HELLO.png
    ├── THANK-YOU.png
    └── ... (500+ signs)
```

---

## 🚀 Installation

### 📋 Prerequisites

Before you begin, ensure you have the following installed:

| Requirement | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.10+ | Backend runtime |
| **Node.js** | 18+ | Frontend runtime |
| **FFmpeg** | Latest | Audio processing |
| **Git** | Latest | Version control |

### 📥 Clone the Repository

```bash
git clone https://github.com/yourusername/scribe.git
cd scribe
```

---

### 🔧 Backend Setup

<details>
<summary><b>Click to expand backend installation steps</b></summary>

#### Step 1: Create Virtual Environment

```bash
cd backend

# Windows
python -m venv venv
venv\Scripts\activate

# Linux/MacOS
python -m venv venv
source venv/bin/activate
```

#### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

#### Step 3: Configure Environment

Create a `.env` file in the `backend/` directory:

```env
# ═══════════════════════════════════════════════════════════
# 🎤 WHISPER CONFIGURATION
# ═══════════════════════════════════════════════════════════
# Model sizes: tiny | base | small | medium | large
# Larger = more accurate but slower
WHISPER_MODEL=base

# ═══════════════════════════════════════════════════════════
# 🌍 TRANSLATION CONFIGURATION
# ═══════════════════════════════════════════════════════════
GOOGLE_TRANSLATE_API_KEY=your_api_key_here

# ═══════════════════════════════════════════════════════════
# 🔊 TEXT-TO-SPEECH CONFIGURATION
# ═══════════════════════════════════════════════════════════
PIPER_EN_VOICE=voices/en_US-amy-low.onnx
PIPER_HI_VOICE=voices/hi_IN-rohan-medium.onnx

# ═══════════════════════════════════════════════════════════
# 🚀 SERVER CONFIGURATION
# ═══════════════════════════════════════════════════════════
PORT=8000
```

#### Step 4: Start the Server

```bash
# Development mode with auto-reload
uvicorn app:app --reload --port 8000

# Production mode
uvicorn app:app --host 0.0.0.0 --port 8000
```

</details>

---

### 🎨 Frontend Setup

<details>
<summary><b>Click to expand frontend installation steps</b></summary>

#### Step 1: Install Dependencies

```bash
cd frontend

# Using npm
npm install

# Using bun (faster)
bun install
```

#### Step 2: Start Development Server

```bash
# Using npm
npm run dev

# Using bun
bun dev
```

#### Step 3: Build for Production

```bash
npm run build
npm run preview
```

</details>

---

### ✅ Verify Installation

Once both servers are running:

| Service | URL | Status Check |
|---------|-----|--------------|
| **Frontend** | http://localhost:5173 | Should show landing page |
| **Backend API** | http://localhost:8000 | Should return `{"status": "ok"}` |
| **API Docs** | http://localhost:8000/docs | Interactive Swagger UI |

---

## 📖 Usage

### 🔄 Translation Mode

1. Navigate to the **Translation** page
2. Enter text or click the microphone to speak
3. Watch as your words are converted to ISL signs
4. View individual sign illustrations with descriptions

### 🎤 Speak Mode

1. Click the **Speak** button
2. Grant microphone permissions
3. Speak naturally - Scribe will transcribe and translate
4. Results appear in real-time

### 🚨 Emergency Mode

Quick access to common emergency phrases:
- "I need help"
- "Call an ambulance"
- "Where is the hospital?"
- And more...

---

## 📚 API Reference

### Base URL

```
http://localhost:8000
```

### Endpoints

<details>
<summary><b>GET /health</b> - Health Check</summary>

**Response:**
```json
{
  "status": "ok"
}
```
</details>

<details>
<summary><b>GET /api/config</b> - Get Configuration</summary>

**Response:**
```json
{
  "google_translate_api_key": "***"
}
```
</details>

<details>
<summary><b>POST /api/translate</b> - Translate to Signs</summary>

**Request (Form Data):**
| Field | Type | Description |
|-------|------|-------------|
| `text` | string | Text to translate |
| `audio` | file | Audio file to transcribe |

*Note: Provide either `text` OR `audio`, not both.*

**Response:**
```json
{
  "original_text": "Hello, how are you?",
  "gloss": ["HELLO", "HOW", "YOU"],
  "signs": [
    {
      "word": "HELLO",
      "found": true,
      "image_url": "/signs/HELLO.png"
    }
  ]
}
```
</details>

<details>
<summary><b>POST /api/tts</b> - Text-to-Speech</summary>

**Request (Form Data):**
| Field | Type | Description |
|-------|------|-------------|
| `text` | string | Text to synthesize |
| `lang` | string | Language code (`en` or `hi`) |

**Response:** Audio stream (WAV format)
</details>

---

## 🛠️ Technology Stack

<div align="center">

### Frontend

[![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react)](https://reactjs.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=flat-square&logo=typescript)](https://typescriptlang.org)
[![Vite](https://img.shields.io/badge/Vite-5-646CFF?style=flat-square&logo=vite)](https://vitejs.dev)
[![Tailwind](https://img.shields.io/badge/Tailwind-3-06B6D4?style=flat-square&logo=tailwindcss)](https://tailwindcss.com)
[![shadcn/ui](https://img.shields.io/badge/shadcn/ui-Latest-000000?style=flat-square)](https://ui.shadcn.com)

### Backend

[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![Whisper](https://img.shields.io/badge/Whisper-OpenAI-412991?style=flat-square&logo=openai)](https://github.com/openai/whisper)
[![Piper](https://img.shields.io/badge/Piper_TTS-Latest-FF6B6B?style=flat-square)](https://github.com/rhasspy/piper)

### AI/ML

[![ChromaDB](https://img.shields.io/badge/ChromaDB-Latest-FF6B6B?style=flat-square)](https://trychroma.com)
[![Sentence Transformers](https://img.shields.io/badge/Sentence_Transformers-Latest-FFD43B?style=flat-square)](https://sbert.net)
[![Gemini](https://img.shields.io/badge/Gemini-API-4285F4?style=flat-square&logo=google)](https://ai.google.dev)

</div>

---

## 📱 Application Pages

| Page | Route | Description | Features |
|------|-------|-------------|----------|
| 🏠 **Landing** | `/` | Welcome page | App introduction, quick start |
| 🔄 **Translation** | `/translate` | Main interface | Text input, sign display, history |
| 🎤 **Speak** | `/speak` | Voice mode | Real-time transcription, hands-free |
| 🚨 **Emergency** | `/emergency` | Quick phrases | One-tap emergency signs |

---

## 🤝 Contributing

We welcome contributions from the community! Here's how you can help:

### 🐛 Report Bugs

Found a bug? [Open an issue](https://github.com/yourusername/scribe/issues) with:
- Clear description
- Steps to reproduce
- Expected vs actual behavior

### 💡 Suggest Features

Have an idea? We'd love to hear it! [Open a feature request](https://github.com/yourusername/scribe/issues).

### 🔧 Submit Code

1. **Fork** the repository
2. **Create** a feature branch
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Commit** your changes
   ```bash
   git commit -m '✨ Add amazing feature'
   ```
4. **Push** to your branch
   ```bash
   git push origin feature/amazing-feature
   ```
5. **Open** a Pull Request

### 📝 Commit Convention

| Emoji | Type | Description |
|-------|------|-------------|
| ✨ | `feat` | New feature |
| 🐛 | `fix` | Bug fix |
| 📚 | `docs` | Documentation |
| 💄 | `style` | UI/styling |
| ♻️ | `refactor` | Code refactor |
| 🧪 | `test` | Testing |

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2024 Scribe Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software...
```

---

## 🙏 Acknowledgments

<table>
<tr>
<td align="center">
<a href="https://github.com/openai/whisper">
<img src="https://img.shields.io/badge/OpenAI-Whisper-412991?style=for-the-badge&logo=openai" />
</a>
<br />
Speech Recognition
</td>
<td align="center">
<a href="https://github.com/rhasspy/piper">
<img src="https://img.shields.io/badge/Piper-TTS-FF6B6B?style=for-the-badge" />
</a>
<br />
Text-to-Speech
</td>
<td align="center">
<a href="https://www.trychroma.com/">
<img src="https://img.shields.io/badge/Chroma-DB-FF6B6B?style=for-the-badge" />
</a>
<br />
Vector Storage
</td>
<td align="center">
<a href="https://ui.shadcn.com/">
<img src="https://img.shields.io/badge/shadcn-ui-000000?style=for-the-badge" />
</a>
<br />
UI Components
</td>
</tr>
</table>

---

<div align="center">

### ⭐ Star this repo if you find it helpful!

**Made with ❤️ for the Deaf Community**

[⬆ Back to Top](#️-scribe)

</div>
