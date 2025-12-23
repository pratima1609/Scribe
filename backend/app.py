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
from services.translation import LibreTranslateClient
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


@app.post("/api/translate")
async def translate(
    audio: UploadFile = File(None), 
    text: str = Form(None),
    apply_emotion: bool = Form(True),
    emotion: str = Form(None)
):
    try:
        result = pipeline.process(
            audio_file=audio, 
            text=text,
            apply_emotion=apply_emotion,
            emotion=emotion if emotion and emotion.strip() else None
        )
        return JSONResponse(result)
    except ValueError as exc:
        # Return explicit error back to client (e.g., short audio)
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Processing failed: {exc}") from exc


@app.post("/api/emotion-translate")
async def emotion_translate(
    audio: UploadFile = File(None),
    text: str = Form(None),
    apply_emotion: bool = Form(True),
    emotion: str = Form(None),
    auto_detect_emotion: bool = Form(True)
):
    """
    Enhanced translation endpoint with full emotion enhancement pipeline
    Automatically handles: text → gloss → RAG → emotion detection → enhancement
    """
    try:
        # Use the enhanced pipeline with emotion support
        result = pipeline.process(
            audio_file=audio,
            text=text,
            apply_emotion=apply_emotion,
            emotion=emotion if emotion and emotion.strip() else None
        )
        
        # Add emotion metadata to response
        emotion_metadata = {
            "emotion_enhanced": apply_emotion,
            "auto_detect_emotion": auto_detect_emotion,
            "available_emotions": [
                "happy", "sad", "grateful", "excited", 
                "surprised", "angry", "confused", "neutral"
            ]
        }
        
        result["emotion_metadata"] = emotion_metadata
        
        return JSONResponse(result)
        
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Enhanced translation failed: {exc}") from exc


@app.get("/api/emotions")
async def get_available_emotions():
    """Get list of available emotions for the frontend"""
    try:
        from emotion_enhancer import get_emotion_enhancer
        enhancer = get_emotion_enhancer()
        emotions = list(enhancer.EMOTION_PROMPTS.keys())
        
        return JSONResponse({
            "emotions": emotions,
            "default_emotion": "neutral",
            "auto_detect_available": True
        })
    except ImportError:
        return JSONResponse({
            "emotions": ["neutral"],
            "default_emotion": "neutral", 
            "auto_detect_available": False,
            "message": "Emotion enhancement not available"
        })


@app.get("/api/database-stats")
async def get_database_stats():
    """Get RAG database statistics"""
    try:
        stats = rag_engine.get_database_stats()
        return JSONResponse({
            "total_signs": stats["total_signs"],
            "languages": stats["languages"],
            "sample_glosses": stats["glosses"][:20],  # First 20 glosses
            "emotion_enhancement_enabled": rag_engine.emotion_enabled
        })
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {exc}")


@app.post("/api/direct-gloss")
async def direct_gloss_translation(
    gloss: str = Form(...),
    apply_emotion: bool = Form(True),
    emotion: str = Form(None)
):
    """
    Direct gloss to sign translation (bypasses text-to-gloss conversion)
    Useful for testing specific signs
    """
    try:
        result = rag_engine.retrieve_single_gloss(
            gloss=gloss.upper(),
            language="ISL"
        )
        
        # Format response similar to main pipeline
        if result.get("found"):
            signs_payload = []
            for match in result["matches"]:
                signs_payload.append({
                    "gloss": match["gloss"],
                    "image_url": f"/signs/{match['gloss']}.png" if match.get("illustration_url") else None,
                    "exists": True,
                    "source": "rag-direct",
                    "similarity": match.get("similarity", 1.0),
                    "emotion_enhanced": False,  # Could be enhanced here
                    "emotion": None
                })
            
            return JSONResponse({
                "captions": {
                    "original": gloss,
                    "translated": gloss
                },
                "gloss": [gloss.upper()],
                "signs": signs_payload
            })
        else:
            return JSONResponse({
                "captions": {
                    "original": gloss,
                    "translated": gloss
                },
                "gloss": [gloss.upper()],
                "signs": [],
                "fallback": result.get("fallback")
            })
            
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Direct gloss translation failed: {exc}")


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
        reload=True,
    )
