"""
Emotion Enhancement for Sign Language Illustrations
Applies emotions/expressions to existing RAG illustrations using Image-to-Image diffusion
"""
import torch
from diffusers import StableDiffusionImg2ImgPipeline, LCMScheduler
from PIL import Image
import hashlib
from typing import Optional, Dict, Any, Tuple
from pathlib import Path
import config
import requests
from io import BytesIO
import numpy as np

class EmotionEnhancer:
    """
    Enhance existing sign language illustrations with emotions using Img2Img diffusion
    """
    
    # Emotion mapping for prompts
    EMOTION_PROMPTS = {
        "happy": "smiling face, warm eyes, cheerful expression, positive emotion",
        "sad": "sad expression, downcast eyes, melancholic face, somber mood",
        "angry": "frowning face, intense eyes, stern expression, serious mood",
        "excited": "wide smile, bright eyes, enthusiastic expression, energetic",
        "grateful": "warm smile, appreciative eyes, thankful expression, gentle",
        "neutral": "neutral expression, calm face, professional demeanor",
        "surprised": "wide eyes, open mouth, astonished expression, shocked",
        "confused": "puzzled expression, questioning eyes, uncertain look",
    }
    
    def __init__(
        self,
        model_id: str = "runwayml/stable-diffusion-v1-5",
        use_lcm: bool = True,
        device: Optional[str] = None,
        enable_cache: bool = True,
        cache_dir: Optional[Path] = None,
        lazy_load: bool = True
    ):
        """
        Initialize emotion enhancement model
        
        Args:
            model_id: HuggingFace model ID for Img2Img
            use_lcm: Use LCM scheduler for faster generation (4-8 steps)
            device: Device to use ('cuda', 'cpu', or None for auto)
            enable_cache: Enable emotion variant caching
            cache_dir: Directory to cache enhanced images
            lazy_load: Load model only when first needed
        """
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.enable_cache = enable_cache
        self.cache_dir = cache_dir or Path(config.DATA_DIR) / "emotion_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.lazy_load = lazy_load
        self.model_id = model_id
        self.use_lcm = use_lcm
        
        # Initialize pipeline as None for lazy loading
        self.pipe = None
        
        if not lazy_load:
            self._load_model()
        else:
            print(f"Emotion enhancer initialized (lazy loading enabled)")
    
    def _load_model(self):
        """Load the diffusion model (called on first use if lazy loading)"""
        if self.pipe is not None:
            return
            
        print(f"Loading Img2Img model: {self.model_id} on {self.device}")
        
        try:
            # Load Img2Img pipeline (not text-to-image)
            self.pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
                self.model_id,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                safety_checker=None,
                requires_safety_checker=False
            )
            
            # Use LCM scheduler for faster generation
            if self.use_lcm:
                self.pipe.scheduler = LCMScheduler.from_config(self.pipe.scheduler.config)
            
            self.pipe = self.pipe.to(self.device)
            
            # Memory optimizations
            if hasattr(self.pipe, "enable_attention_slicing"):
                self.pipe.enable_attention_slicing()
            if hasattr(self.pipe, "enable_vae_slicing"):
                self.pipe.enable_vae_slicing()
            
            if self.device == "cuda":
                self.pipe.enable_model_cpu_offload()
            
            print(f"Emotion enhancement model loaded successfully")
            
        except Exception as e:
            print(f"Warning: Could not load emotion enhancement model: {e}")
            print("Emotion enhancement will be disabled")
            self.pipe = None
    
    def _detect_emotion(self, text: str, context: str = "") -> str:
        """
        Detect emotion from text/context (simple rule-based, can be enhanced with ML)
        
        Args:
            text: Input text
            context: Additional context
            
        Returns:
            Emotion label (happy, sad, angry, etc.)
        """
        text_lower = (text + " " + context).lower()
        
        # Simple keyword-based detection (can be replaced with ML model)
        if any(word in text_lower for word in ["thank", "grateful", "appreciate"]):
            return "grateful"
        elif any(word in text_lower for word in ["happy", "joy", "excited", "great"]):
            return "happy"
        elif any(word in text_lower for word in ["sad", "sorry", "unhappy"]):
            return "sad"
        elif any(word in text_lower for word in ["angry", "mad", "frustrated"]):
            return "angry"
        elif any(word in text_lower for word in ["surprise", "wow", "amazing"]):
            return "surprised"
        else:
            return "neutral"  # Default
    
    def _get_cache_path(self, base_image_url: str, emotion: str) -> Path:
        """Get cache file path for emotion variant"""
        # Create hash from base image URL + emotion
        cache_key = hashlib.md5(f"{base_image_url}_{emotion}".encode()).hexdigest()
        return self.cache_dir / f"{cache_key}_{emotion}.png"
    
    def _load_from_cache(self, base_image_url: str, emotion: str) -> Optional[Image.Image]:
        """Load emotion variant from cache if exists"""
        if not self.enable_cache:
            return None
        
        cache_path = self._get_cache_path(base_image_url, emotion)
        if cache_path.exists():
            return Image.open(cache_path)
        return None
    
    def _save_to_cache(self, image: Image.Image, base_image_url: str, emotion: str):
        """Save emotion variant to cache"""
        if not self.enable_cache:
            return
        
        cache_path = self._get_cache_path(base_image_url, emotion)
        image.save(cache_path, "PNG")
    
    def _load_base_image(self, image_url: str) -> Image.Image:
        """Load base image from URL or local path"""
        if image_url.startswith("http"):
            response = requests.get(image_url)
            return Image.open(BytesIO(response.content)).convert("RGB")
        else:
            # Local path
            return Image.open(image_url).convert("RGB")
    
    def _create_emotion_prompt(
        self, 
        gloss: str, 
        emotion: str, 
        language: str = config.DEFAULT_LANGUAGE
    ) -> Tuple[str, str]:
        """
        Create prompt for emotion enhancement
        
        Args:
            gloss: Sign language gloss
            emotion: Emotion to apply
            language: Sign language name
        
        Returns:
            (prompt, negative_prompt) tuple
        """
        emotion_desc = self.EMOTION_PROMPTS.get(emotion, self.EMOTION_PROMPTS["neutral"])
        
        prompt = (
            f"person performing {language} sign language sign '{gloss}', "
            f"{emotion_desc}, "
            f"preserving exact hand positions and gestures, "
            f"high quality, detailed, professional illustration"
        )
        
        negative_prompt = (
            "blurry, distorted hands, changed hand positions, "
            "multiple people, background clutter, text overlay"
        )
        
        return prompt, negative_prompt
    
    def enhance_with_emotion(
        self,
        base_image_url: str,
        gloss: str,
        emotion: Optional[str] = None,
        text: str = "",
        context: str = "",
        language: str = config.DEFAULT_LANGUAGE,
        strength: float = 0.4,  # How much to change (0.0-1.0), lower = preserve more
        num_inference_steps: int = 4,  # LCM: 4-8 steps
        guidance_scale: float = 1.5,  # LCM: 1.0-2.0
        seed: Optional[int] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Enhance base illustration with emotion
        
        Args:
            base_image_url: URL or path to base illustration from RAG
            gloss: Sign language gloss
            emotion: Emotion to apply (auto-detected if None)
            text: Input text for emotion detection
            context: Additional context
            language: Sign language name
            strength: Image-to-image strength (0.0-1.0)
            num_inference_steps: Number of diffusion steps
            guidance_scale: Guidance scale
            seed: Random seed
            use_cache: Use cached variant if available
        
        Returns:
            Dictionary with enhanced image and metadata
        """
        # Load model if not already loaded (lazy loading)
        if self.lazy_load and self.pipe is None:
            self._load_model()
        
        # If model failed to load, return original
        if self.pipe is None:
            return {
                "image": None,
                "base_image_url": base_image_url,
                "gloss": gloss,
                "emotion": emotion or "neutral",
                "cached": False,
                "source": "original",
                "error": "Emotion enhancement model not available"
            }
        
        # Auto-detect emotion if not provided
        if emotion is None:
            emotion = self._detect_emotion(text, context)
        
        # Check cache first
        if use_cache and self.enable_cache:
            cached_image = self._load_from_cache(base_image_url, emotion)
            if cached_image:
                return {
                    "image": cached_image,
                    "base_image_url": base_image_url,
                    "gloss": gloss,
                    "emotion": emotion,
                    "cached": True,
                    "source": "emotion_cache"
                }
        
        # Load base image
        base_image = self._load_base_image(base_image_url)
        
        # Resize if needed (maintain aspect ratio)
        if base_image.size[0] > 512 or base_image.size[1] > 512:
            base_image.thumbnail((512, 512), Image.Resampling.LANCZOS)
        
        # Create prompt
        prompt, negative_prompt = self._create_emotion_prompt(gloss, emotion, language)
        
        # Generate enhanced image
        generator = torch.Generator(device=self.device)
        if seed is not None:
            generator.manual_seed(seed)
        
        with torch.inference_mode():
            result = self.pipe(
                prompt=prompt,
                image=base_image,
                negative_prompt=negative_prompt,
                strength=strength,  # Key parameter: how much to change
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                generator=generator
            )
        
        enhanced_image = result.images[0]
        
        # Save to cache
        if use_cache:
            self._save_to_cache(enhanced_image, base_image_url, emotion)
        
        return {
            "image": enhanced_image,
            "base_image_url": base_image_url,
            "gloss": gloss,
            "emotion": emotion,
            "cached": False,
            "source": "generated",
            "prompt": prompt,
            "strength": strength,
            "steps": num_inference_steps
        }
    
    def enhance_batch(
        self,
        base_images: list,  # List of (image_url, gloss, text) tuples
        language: str = config.DEFAULT_LANGUAGE,
        **kwargs
    ) -> list:
        """Enhance multiple images in batch (optimized)"""
        results = []
        for item in base_images:
            if isinstance(item, tuple):
                image_url, gloss, text = item
            else:
                image_url, gloss, text = item["url"], item["gloss"], item.get("text", "")
            
            result = self.enhance_with_emotion(
                base_image_url=image_url,
                gloss=gloss,
                text=text,
                language=language,
                **kwargs
            )
            results.append(result)
        return results

# Global instance
_emotion_enhancer = None

def get_emotion_enhancer(**kwargs) -> EmotionEnhancer:
    """Get or create global emotion enhancer instance with lazy loading by default"""
    global _emotion_enhancer
    if _emotion_enhancer is None:
        # Enable lazy loading by default to speed up initialization
        if 'lazy_load' not in kwargs:
            kwargs['lazy_load'] = True
        _emotion_enhancer = EmotionEnhancer(**kwargs)
    return _emotion_enhancer