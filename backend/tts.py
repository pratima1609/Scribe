from pathlib import Path

from services.tts_piper import get_piper_service


BASE_DIR = Path(__file__).resolve().parent
VOICES_DIR = BASE_DIR / "voices"

svc = get_piper_service(
    VOICES_DIR / "en_US-amy-low.onnx",
    VOICES_DIR / "hi_IN-rohan-medium.onnx",
)

for lang, text, out in [
    ("en", "hello this is piper", "test_en.wav"),
    ("hi", "नमस्ते, यह पाइपर है", "test_hi.wav"),
]:
    audio = svc.synthesize(text, lang=lang)
    with open(BASE_DIR / out, "wb") as f:
        f.write(audio)
    print("wrote", out, "bytes", len(audio))
