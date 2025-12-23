# 🎭 Diffusion Model Integration for Emotion Enhancement

## Overview

This document describes the integration of a diffusion model for emotion enhancement in the sign language RAG system. The diffusion model applies emotional expressions to existing sign language illustrations while preserving accurate hand positions and gestures.

## Key Features

✅ **Emotion Enhancement**: Applies facial expressions and emotional context to signs  
✅ **Preserves Accuracy**: Maintains correct hand positions from RAG database  
✅ **Performance Optimized**: Caching and batch processing for speed  
✅ **Auto Emotion Detection**: Detects emotions from input text  
✅ **Multiple Emotions**: Supports happy, sad, grateful, excited, etc.  
✅ **Fallback Support**: Works without GPU (CPU mode available)  

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    ENHANCED RAG PIPELINE                        │
│                                                                 │
│  User Input: "Thank you so much!" (emotion: grateful)          │
│       │                                                         │
│       ▼                                                         │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  1. Text → Gloss Conversion                             │   │
│  │     "Thank you so much!" → ["THANK-YOU"]               │   │
│  └─────────────────────┬───────────────────────────────────┘   │
│                        │                                       │
│                        ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  2. RAG Vector Search                                   │   │
│  │     Search for "THANK-YOU" → Base illustration found   │   │
│  └─────────────────────┬───────────────────────────────────┘   │
│                        │                                       │
│                        ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  3. Emotion Detection                                   │   │
│  │     "Thank you so much!" → "grateful"                   │   │
│  └─────────────────────┬───────────────────────────────────┘   │
│                        │                                       │
│                        ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  4. Check Emotion Cache                                 │   │
│  │     Key: "THANK-YOU_grateful"                           │   │
│  │     ├─ Found → Return cached (10-20ms)                 │   │
│  │     └─ Not found → Continue to generation              │   │
│  └─────────────────────┬───────────────────────────────────┘   │
│                        │                                       │
│                        ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  5. Diffusion Model Enhancement                         │   │
│  │                                                         │   │
│  │     Input: Base THANK-YOU illustration                  │   │
│  │     Emotion: "grateful"                                 │   │
│  │     Prompt: "person performing ISL sign THANK-YOU,     │   │
│  │              warm smile, appreciative eyes,            │   │
│  │              thankful expression, gentle,              │   │
│  │              preserving exact hand positions"          │   │
│  │                                                         │   │
│  │     Process: Image-to-Image Diffusion                  │   │
│  │     ┌─────────────────────────────────────────────┐     │   │
│  │     │  Base Image → VAE Encoder → Latent Space   │     │   │
│  │     │  + Emotion Prompt → Text Encoder           │     │   │
│  │     │  → Diffusion Process (4-8 steps)          │     │   │
│  │     │  → VAE Decoder → Enhanced Image            │     │   │
│  │     └─────────────────────────────────────────────┘     │   │
│  │                                                         │   │
│  │     Output: THANK-YOU with grateful expression         │   │
│  └─────────────────────┬───────────────────────────────────┘   │
│                        │                                       │
│                        ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  6. Cache & Return Enhanced Sign                        │   │
│  │     • Save to cache: "THANK-YOU_grateful.png"          │   │
│  │     • Return enhanced illustration                      │   │
│  │     • Include emotion metadata                          │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Installation

### 1. Install Dependencies

```bash
# Navigate to rag-model directory
cd rag-model

# Install diffusion model dependencies
pip install diffusers>=0.21.0
pip install transformers>=4.30.0
pip install accelerate>=0.20.0
pip install safetensors>=0.3.0

# Optional: For advanced emotion detection
pip install opencv-python>=4.8.0

# Or install all at once
pip install -r requirements.txt
```

### 2. GPU Setup (Recommended)

For best performance, use a GPU with at least 4GB VRAM:

```bash
# Install PyTorch with CUDA support
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# Verify GPU availability
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

### 3. Model Download

The diffusion model will be automatically downloaded on first use (~2GB):

- **Stable Diffusion 1.5**: `runwayml/stable-diffusion-v1-5`
- **LCM Scheduler**: For faster generation (4-8 steps vs 20-50)

## Usage

### Basic Usage

```python
from rag_engine import get_rag_engine

# Initialize RAG engine with emotion enhancement
rag = get_rag_engine()

# Retrieve signs with emotion enhancement
result = rag.retrieve_signs(
    "Thank you so much!",
    apply_emotion=True  # Enable emotion enhancement
)

# Check results
for sign in result['found_signs']:
    if sign.get('emotion_enhanced'):
        print(f"Enhanced {sign['gloss']} with {sign['emotion']} emotion")
        # sign['enhanced_image'] contains the PIL Image
```

### Advanced Usage

```python
from emotion_enhancer import get_emotion_enhancer

# Initialize emotion enhancer directly
enhancer = get_emotion_enhancer()

# Enhance specific image with custom parameters
result = enhancer.enhance_with_emotion(
    base_image_url="path/to/sign.png",
    gloss="THANK-YOU",
    emotion="grateful",
    text="Thank you so much!",
    strength=0.4,  # How much to change (0.0-1.0)
    num_inference_steps=4,  # LCM: 4-8 steps
    guidance_scale=1.5,  # LCM: 1.0-2.0
    seed=42  # For reproducible results
)

enhanced_image = result['image']  # PIL Image
emotion_applied = result['emotion']  # "grateful"
was_cached = result['cached']  # True/False
```

### Backend API Integration

```python
# Updated backend API supports emotion parameters
import requests

response = requests.post("http://localhost:8000/api/translate", data={
    "text": "Thank you so much!",
    "apply_emotion": True,
    "emotion": "grateful"  # Optional: auto-detected if not provided
})

result = response.json()

for sign in result['signs']:
    if sign.get('emotion_enhanced'):
        print(f"Sign {sign['gloss']} enhanced with {sign['emotion']}")
```

## Supported Emotions

The system supports the following emotions with optimized prompts:

| Emotion | Keywords | Description |
|---------|----------|-------------|
| **happy** | happy, joy, excited, great | Smiling face, warm eyes, cheerful expression |
| **grateful** | thank, grateful, appreciate | Warm smile, appreciative eyes, thankful expression |
| **sad** | sad, sorry, unhappy | Sad expression, downcast eyes, melancholic face |
| **angry** | angry, mad, frustrated | Frowning face, intense eyes, stern expression |
| **excited** | excited, amazing, wow | Wide smile, bright eyes, enthusiastic expression |
| **surprised** | surprise, wow, amazing | Wide eyes, open mouth, astonished expression |
| **confused** | confused, uncertain | Puzzled expression, questioning eyes |
| **neutral** | (default) | Neutral expression, calm face, professional |

### Adding Custom Emotions

```python
from emotion_enhancer import get_emotion_enhancer

enhancer = get_emotion_enhancer()

# Add custom emotion prompt
enhancer.EMOTION_PROMPTS["custom_emotion"] = "your custom prompt description"

# Use custom emotion
result = enhancer.enhance_with_emotion(
    base_image_url="sign.png",
    gloss="HELLO",
    emotion="custom_emotion"
)
```

## Performance Optimization

### Caching System

The system implements multi-level caching for optimal performance:

```python
# Cache locations
data/
├── emotion_cache/           # Enhanced images cache
│   ├── abc123_happy.png    # Cached emotion variants
│   └── def456_grateful.png
├── embedding_cache.pkl     # Text embeddings cache
└── performance_cache/      # Query results cache
    ├── query_cache.pkl
    └── embedding_cache.pkl
```

### Performance Metrics

| Scenario | First Time | Cached | Improvement |
|----------|------------|--------|-------------|
| **Emotion Enhancement** | 1-3 seconds | 10-20ms | **150x faster** |
| **RAG Query** | 50-100ms | 10-20ms | **5x faster** |
| **Full Pipeline** | 1-4 seconds | 50-100ms | **20-40x faster** |

### Memory Usage

| Component | GPU Memory | System RAM |
|-----------|------------|------------|
| **Stable Diffusion 1.5** | ~3GB | ~2GB |
| **Sentence Transformers** | ~500MB | ~1GB |
| **ChromaDB** | - | ~500MB |
| **Cache** | - | ~100-500MB |
| **Total** | **~4GB** | **~4GB** |

## Configuration

### Environment Variables

```bash
# Optional: Specify device
export TORCH_DEVICE="cuda"  # or "cpu"

# Optional: Model configuration
export DIFFUSION_MODEL="runwayml/stable-diffusion-v1-5"
export USE_LCM_SCHEDULER="true"

# Optional: Cache settings
export EMOTION_CACHE_DIR="./data/emotion_cache"
export ENABLE_EMOTION_CACHE="true"
```

### Code Configuration

```python
# In config.py or initialization
from emotion_enhancer import get_emotion_enhancer

enhancer = get_emotion_enhancer(
    model_id="runwayml/stable-diffusion-v1-5",
    use_lcm=True,  # Fast generation
    device="cuda",  # or "cpu"
    enable_cache=True,
    cache_dir=Path("./data/emotion_cache")
)
```

## Testing

### Run Test Suite

```bash
# Navigate to rag-model directory
cd rag-model

# Run comprehensive tests
python test_emotion_enhancement.py
```

### Expected Output

```
🧪 RAG Model + Diffusion Enhancement Test Suite
============================================================

Emotion Enhancement:
----------------------------------------
🎭 Testing Emotion Enhancement...
  Initializing emotion enhancer...
  ✓ Emotion enhancer loaded on device: cuda
  Testing emotion detection...
    ✓ 'Thank you so much!' → grateful (expected: grateful)
    ✓ 'I'm so happy today!' → happy (expected: happy)
    ✓ 'This is amazing!' → excited (expected: excited)
  ✓ Emotion detection tests completed
  ✓ Enhancement result: emotion=grateful, cached=False

Performance Optimization:
----------------------------------------
⚡ Testing Performance Optimizations...
  ✓ Performance optimizer loaded
  ✓ Query cache working
  ✓ Performance monitoring working (avg: 12.34ms)
  ✓ Batch processor initialized (batch_size: 32)

📋 Test Summary:
  ✓ PASS: Emotion Enhancement
  ✓ PASS: Performance Optimization
  ✓ PASS: RAG Integration
  ✓ PASS: Pipeline Integration
  ✓ PASS: Performance Benchmarks

Results: 5/5 tests passed
🎉 All tests passed!
```

## Troubleshooting

### Common Issues

#### 1. CUDA Out of Memory

```bash
# Error: RuntimeError: CUDA out of memory
```

**Solutions:**
```python
# Reduce batch size
enhancer = get_emotion_enhancer()
enhancer.batch_size = 16  # Default: 32

# Use CPU instead
enhancer = get_emotion_enhancer(device="cpu")

# Enable memory optimizations
enhancer.pipe.enable_attention_slicing()
enhancer.pipe.enable_vae_slicing()
```

#### 2. Model Download Issues

```bash
# Error: Connection timeout downloading models
```

**Solutions:**
```bash
# Pre-download models
python -c "from diffusers import StableDiffusionImg2ImgPipeline; StableDiffusionImg2ImgPipeline.from_pretrained('runwayml/stable-diffusion-v1-5')"

# Use local model path
enhancer = get_emotion_enhancer(model_id="/path/to/local/model")
```

#### 3. Import Errors

```bash
# Error: ModuleNotFoundError: No module named 'diffusers'
```

**Solutions:**
```bash
# Install missing dependencies
pip install diffusers transformers accelerate

# Check installation
python -c "import diffusers; print(diffusers.__version__)"
```

#### 4. Slow Performance

**Solutions:**
```python
# Enable all optimizations
enhancer = get_emotion_enhancer(
    use_lcm=True,  # Fast scheduler
    enable_cache=True  # Cache results
)

# Use GPU if available
enhancer = get_emotion_enhancer(device="cuda")

# Reduce quality for speed
result = enhancer.enhance_with_emotion(
    base_image_url="sign.png",
    gloss="HELLO",
    num_inference_steps=4,  # Minimum steps
    strength=0.3  # Less change = faster
)
```

### Performance Tuning

#### For Speed (Real-time Applications)

```python
enhancer = get_emotion_enhancer(
    use_lcm=True,
    device="cuda",
    enable_cache=True
)

# Fast settings
result = enhancer.enhance_with_emotion(
    base_image_url="sign.png",
    gloss="HELLO",
    num_inference_steps=4,  # 4-8 for LCM
    guidance_scale=1.5,     # 1.0-2.0 for LCM
    strength=0.3            # Lower = faster
)
```

#### For Quality (Offline Processing)

```python
enhancer = get_emotion_enhancer(
    model_id="stabilityai/stable-diffusion-xl-base-1.0",  # Higher quality
    use_lcm=False,
    device="cuda"
)

# Quality settings
result = enhancer.enhance_with_emotion(
    base_image_url="sign.png",
    gloss="HELLO",
    num_inference_steps=20,  # More steps
    guidance_scale=7.5,      # Standard guidance
    strength=0.5             # More change
)
```

## API Reference

### EmotionEnhancer Class

```python
class EmotionEnhancer:
    def __init__(
        self,
        model_id: str = "runwayml/stable-diffusion-v1-5",
        use_lcm: bool = True,
        device: Optional[str] = None,
        enable_cache: bool = True,
        cache_dir: Optional[Path] = None
    )
    
    def enhance_with_emotion(
        self,
        base_image_url: str,
        gloss: str,
        emotion: Optional[str] = None,
        text: str = "",
        context: str = "",
        language: str = "ISL",
        strength: float = 0.4,
        num_inference_steps: int = 4,
        guidance_scale: float = 1.5,
        seed: Optional[int] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]
    
    def enhance_batch(
        self,
        base_images: list,
        language: str = "ISL",
        **kwargs
    ) -> list
```

### RAG Engine Integration

```python
class SignLanguageRAG:
    def retrieve_signs(
        self,
        user_text: str,
        language: str = "ISL",
        top_k: int = 3,
        apply_emotion: bool = True,
        emotion: Optional[str] = None
    ) -> Dict[str, Any]
```

### Backend Pipeline Integration

```python
class SignPipeline:
    def process(
        self,
        audio_file: Optional[UploadFile],
        text: Optional[str],
        apply_emotion: bool = True,
        emotion: Optional[str] = None
    ) -> dict
```

## Future Enhancements

### Planned Features

- [ ] **Video Enhancement**: Apply emotions to sign language videos
- [ ] **Advanced Emotion Detection**: ML-based emotion classification
- [ ] **Regional Variations**: Different emotional expressions by culture
- [ ] **Real-time Processing**: Sub-second emotion enhancement
- [ ] **Custom Training**: Fine-tune on sign language specific data
- [ ] **Multi-modal Input**: Emotion from voice tone + text
- [ ] **Emotion Intensity**: Variable emotion strength (subtle to strong)

### Research Directions

- [ ] **ControlNet Integration**: Better hand position preservation
- [ ] **Temporal Consistency**: Consistent emotions across video frames
- [ ] **Facial Landmark Guidance**: Precise facial expression control
- [ ] **Style Transfer**: Apply different artistic styles to signs
- [ ] **3D Enhancement**: Generate 3D emotional expressions

## Contributing

### Adding New Emotions

1. **Define Emotion Prompt**:
```python
# In emotion_enhancer.py
EMOTION_PROMPTS["new_emotion"] = "description of facial expression and mood"
```

2. **Add Detection Keywords**:
```python
# In _detect_emotion method
elif any(word in text_lower for word in ["keyword1", "keyword2"]):
    return "new_emotion"
```

3. **Test New Emotion**:
```python
result = enhancer.enhance_with_emotion(
    base_image_url="test.png",
    gloss="TEST",
    emotion="new_emotion"
)
```

### Performance Improvements

1. **Model Optimization**: Implement model quantization or pruning
2. **Caching Strategies**: Add more sophisticated cache invalidation
3. **Batch Processing**: Optimize batch sizes for different hardware
4. **Memory Management**: Implement dynamic memory allocation

## License & Credits

This emotion enhancement system is built on top of:

- **Stable Diffusion**: Stability AI's diffusion models
- **Diffusers**: Hugging Face's diffusion library
- **Transformers**: Hugging Face's transformer models

Please ensure compliance with respective model licenses when using in production.

---

## Quick Start Checklist

- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Test installation: `python test_emotion_enhancement.py`
- [ ] Initialize RAG engine: `rag = get_rag_engine()`
- [ ] Test emotion enhancement: `rag.retrieve_signs("Thank you!", apply_emotion=True)`
- [ ] Check performance: Monitor cache hit rates and response times
- [ ] Configure for production: Set appropriate batch sizes and cache limits

**🎭 Your sign language system now has emotional intelligence!**