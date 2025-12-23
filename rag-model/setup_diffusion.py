#!/usr/bin/env python3
"""
Setup Script for Diffusion Model Integration
Automates installation and configuration of emotion enhancement
"""
import os
import sys
import subprocess
import platform
from pathlib import Path

def print_header(title):
    """Print formatted header"""
    print(f"\n{'='*60}")
    print(f"🎭 {title}")
    print(f"{'='*60}")

def print_step(step, description):
    """Print formatted step"""
    print(f"\n{step}. {description}")
    print("-" * 40)

def run_command(cmd, description=""):
    """Run command and handle errors"""
    print(f"Running: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        if e.stderr:
            print(f"Error details: {e.stderr}")
        return False

def check_python_version():
    """Check Python version compatibility"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} detected")
        print("❌ Python 3.8+ required for diffusion models")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def check_gpu_availability():
    """Check GPU availability"""
    try:
        import torch
        if torch.cuda.is_available():
            gpu_count = torch.cuda.device_count()
            gpu_name = torch.cuda.get_device_name(0)
            print(f"✅ GPU detected: {gpu_name}")
            print(f"✅ {gpu_count} GPU(s) available")
            return True
        else:
            print("⚠️  No GPU detected - will use CPU (slower)")
            return False
    except ImportError:
        print("⚠️  PyTorch not installed - cannot check GPU")
        return False

def install_dependencies():
    """Install required dependencies"""
    print("Installing diffusion model dependencies...")
    
    dependencies = [
        "diffusers>=0.21.0",
        "transformers>=4.30.0", 
        "accelerate>=0.20.0",
        "safetensors>=0.3.0"
    ]
    
    for dep in dependencies:
        print(f"Installing {dep}...")
        if not run_command(f"pip install {dep}"):
            return False
    
    print("✅ All dependencies installed successfully")
    return True

def install_pytorch_gpu():
    """Install PyTorch with GPU support"""
    system = platform.system().lower()
    
    if system == "windows":
        cmd = "pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118"
    elif system == "linux":
        cmd = "pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118"
    else:  # macOS
        cmd = "pip install torch torchvision"
        print("⚠️  macOS detected - GPU acceleration not available")
    
    print(f"Installing PyTorch for {system}...")
    return run_command(cmd)

def create_directories():
    """Create necessary directories"""
    directories = [
        "data",
        "data/emotion_cache", 
        "data/performance_cache"
    ]
    
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {dir_path}")
    
    return True

def test_installation():
    """Test the installation"""
    print("Testing installation...")
    
    test_script = """
import sys
sys.path.append('.')

try:
    # Test basic imports
    import torch
    import diffusers
    import transformers
    print("✅ Core libraries imported successfully")
    
    # Test GPU
    if torch.cuda.is_available():
        print(f"✅ GPU available: {torch.cuda.get_device_name(0)}")
    else:
        print("⚠️  Using CPU mode")
    
    # Test emotion enhancer
    from emotion_enhancer import get_emotion_enhancer
    print("✅ Emotion enhancer module imported")
    
    # Test RAG integration
    from rag_engine import get_rag_engine
    rag = get_rag_engine()
    print(f"✅ RAG engine initialized (emotion: {rag.emotion_enabled})")
    
    print("🎉 Installation test passed!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Test failed: {e}")
    sys.exit(1)
"""
    
    # Write test script to temporary file
    with open("temp_test.py", "w") as f:
        f.write(test_script)
    
    # Run test
    success = run_command("python temp_test.py")
    
    # Clean up
    if os.path.exists("temp_test.py"):
        os.remove("temp_test.py")
    
    return success

def download_models():
    """Pre-download diffusion models"""
    print("Pre-downloading diffusion models (this may take a few minutes)...")
    
    download_script = """
import sys
sys.path.append('.')

try:
    from diffusers import StableDiffusionImg2ImgPipeline
    print("Downloading Stable Diffusion 1.5...")
    
    # This will download the model to cache
    pipeline = StableDiffusionImg2ImgPipeline.from_pretrained(
        "runwayml/stable-diffusion-v1-5",
        torch_dtype=None  # Use float32 for compatibility
    )
    
    print("✅ Model downloaded successfully")
    
except Exception as e:
    print(f"⚠️  Model download failed: {e}")
    print("Models will be downloaded on first use")
"""
    
    with open("temp_download.py", "w") as f:
        f.write(download_script)
    
    success = run_command("python temp_download.py")
    
    if os.path.exists("temp_download.py"):
        os.remove("temp_download.py")
    
    return success

def create_config_file():
    """Create configuration file"""
    config_content = """# Diffusion Model Configuration
# Generated by setup_diffusion.py

# Model settings
DIFFUSION_MODEL = "runwayml/stable-diffusion-v1-5"
USE_LCM_SCHEDULER = True
ENABLE_EMOTION_CACHE = True

# Performance settings
EMOTION_CACHE_DIR = "./data/emotion_cache"
BATCH_SIZE = 32
MAX_CACHE_SIZE = 1000

# Device settings (auto-detected)
# TORCH_DEVICE = "cuda"  # or "cpu"
"""
    
    config_path = Path("diffusion_config.py")
    with open(config_path, "w") as f:
        f.write(config_content)
    
    print(f"✅ Configuration file created: {config_path}")
    return True

def main():
    """Main setup function"""
    print_header("Diffusion Model Setup for Sign Language RAG")
    
    print("This script will set up emotion enhancement for your sign language system.")
    print("The setup includes:")
    print("  • Installing diffusion model dependencies")
    print("  • Configuring GPU support (if available)")
    print("  • Pre-downloading models")
    print("  • Testing the installation")
    
    # Get user confirmation
    response = input("\nProceed with setup? (y/N): ").strip().lower()
    if response not in ['y', 'yes']:
        print("Setup cancelled.")
        return 1
    
    # Step 1: Check Python version
    print_step(1, "Checking Python Version")
    if not check_python_version():
        return 1
    
    # Step 2: Install PyTorch with GPU support
    print_step(2, "Installing PyTorch")
    gpu_available = False
    
    try:
        import torch
        print("✅ PyTorch already installed")
        gpu_available = check_gpu_availability()
    except ImportError:
        print("PyTorch not found, installing...")
        if not install_pytorch_gpu():
            print("❌ Failed to install PyTorch")
            return 1
        gpu_available = check_gpu_availability()
    
    # Step 3: Install diffusion dependencies
    print_step(3, "Installing Diffusion Dependencies")
    if not install_dependencies():
        return 1
    
    # Step 4: Create directories
    print_step(4, "Creating Directories")
    if not create_directories():
        return 1
    
    # Step 5: Create configuration
    print_step(5, "Creating Configuration")
    if not create_config_file():
        return 1
    
    # Step 6: Test installation
    print_step(6, "Testing Installation")
    if not test_installation():
        print("❌ Installation test failed")
        return 1
    
    # Step 7: Download models (optional)
    print_step(7, "Pre-downloading Models (Optional)")
    response = input("Download models now? This will take 2-5 minutes (y/N): ").strip().lower()
    if response in ['y', 'yes']:
        download_models()
    else:
        print("⚠️  Models will be downloaded on first use")
    
    # Success message
    print_header("Setup Complete!")
    
    print("🎉 Diffusion model integration setup completed successfully!")
    print("\nNext steps:")
    print("1. Test emotion enhancement:")
    print("   python test_emotion_enhancement.py")
    print("\n2. Try the enhanced RAG system:")
    print("   python -c \"from rag_engine import get_rag_engine; rag = get_rag_engine(); print(rag.retrieve_signs('Thank you!', apply_emotion=True))\"")
    print("\n3. Read the documentation:")
    print("   cat DIFFUSION_INTEGRATION.md")
    
    if gpu_available:
        print("\n✅ GPU acceleration is available for fast emotion enhancement!")
    else:
        print("\n⚠️  Using CPU mode - emotion enhancement will be slower but functional")
    
    print("\n🎭 Your sign language system now has emotional intelligence!")
    
    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)