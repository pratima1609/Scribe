import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from io import BytesIO
from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

# Make rag-model modules importable
ROOT_DIR = Path(__file__).resolve().parent.parent
RAG_DIR = ROOT_DIR / "rag-model"
if str(RAG_DIR) not in sys.path:
    sys.path.append(str(RAG_DIR))

# Load environment variables from backend/.env if present
load_dotenv(ROOT_DIR / "backend" / ".env")

import config as rag_config  # type: ignore
from rag_engine import get_rag_engine  # type: ignore
from text_to_gloss import get_text_to_gloss_converter  # type: ignore

from pipeline import SignPipeline
from services.speech import WhisperTranscriber
from services.translation import LibreTranslateClient  # Now uses Google Translate internally
from services.google_translate import GOOGLE_TRANSLATE_API_KEY
from services.tts_piper import get_piper_service

app = FastAPI(title="Scribe Backend", version="0.1")

# Allow local frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static assets (sign illustrations)
signs_dir = ROOT_DIR / "ISL word signs"
app.mount("/signs", StaticFiles(directory=signs_dir), name="signs")

# Core components (loaded once)
rag_engine = get_rag_engine()
converter = get_text_to_gloss_converter()
transcriber = WhisperTranscriber(model_name=os.getenv("WHISPER_MODEL", "base"))
translator = LibreTranslateClient()

# Piper TTS setup (expects voices in backend/voices)
voices_dir = ROOT_DIR / "backend" / "voices"
en_voice_path = Path(os.getenv("PIPER_EN_VOICE", voices_dir / "en_US-amy-low.onnx"))
hi_voice_path = Path(os.getenv("PIPER_HI_VOICE", voices_dir / "hi_IN-ved-ali-low.onnx"))
piper_tts = get_piper_service(en_voice_path, hi_voice_path)

pipeline = SignPipeline(
    rag_engine=rag_engine,
    converter=converter,
    transcriber=transcriber,
    translator=translator,
    signs_dir=signs_dir,
)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.get("/api/config")
async def get_config() -> dict:
    """Return frontend configuration including API keys."""
    return {
        "google_translate_api_key": GOOGLE_TRANSLATE_API_KEY,
    }


@app.post("/api/translate")
async def translate(audio: UploadFile = File(None), text: str = Form(None)):
    try:
        result = pipeline.process(audio_file=audio, text=text)
        return JSONResponse(result)
    except ValueError as exc:
        # Return explicit error back to client (e.g., short audio)
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Processing failed: {exc}") from exc


@app.post("/api/tts")
async def tts(text: str = Form(...), lang: str = Form("en")):
    try:
        normalized_lang = "hi" if lang.lower().startswith("hi") else "en"
        audio_bytes = piper_tts.synthesize(text, lang=normalized_lang)
        return StreamingResponse(BytesIO(audio_bytes), media_type="audio/wav")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"TTS failed: {exc}") from exc


# Convenience entrypoint for `python app.py`
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=False,  # Disabled on Windows to avoid multiprocessing issues
    )
