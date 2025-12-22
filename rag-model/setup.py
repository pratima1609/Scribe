"""
Setup and Installation Script for Sign Language RAG Model
"""
import subprocess
import sys
import os
from pathlib import Path


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def check_python_version():
    """Check if Python version is compatible"""
    print_header("🐍 CHECKING PYTHON VERSION")
    
    version = sys.version_info
    print(f"\n  Current Python: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("\n  ❌ Error: Python 3.8 or higher is required")
        return False
    
    print("  ✅ Python version is compatible")
    return True


def install_dependencies():
    """Install required packages"""
    print_header("📦 INSTALLING DEPENDENCIES")
    
    print("\n  Installing packages from requirements.txt...")
    print("  This may take a few minutes...\n")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "--upgrade"
        ])
        print("\n  ✅ All dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n  ❌ Error installing dependencies: {e}")
        return False


def create_directories():
    """Create necessary directories"""
    print_header("📁 CREATING DIRECTORIES")
    
    directories = [
        "data",
        "data/illustrations"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"  ✅ {directory}/")
    
    return True


def initialize_database():
    """Initialize the vector database"""
    print_header("🗄️  INITIALIZING DATABASE")
    
    print("\n  Running database initialization script...")
    print("  Adding 45+ sample ISL signs...\n")
    
    try:
        subprocess.check_call([sys.executable, "initialize_data.py"])
        print("\n  ✅ Database initialized successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n  ❌ Error initializing database: {e}")
        return False


def run_tests():
    """Run test suite"""
    print_header("🧪 RUNNING TESTS")
    
    print("\n  Running test suite to verify installation...\n")
    
    try:
        subprocess.check_call([sys.executable, "test_rag.py"])
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n  ⚠️  Some tests failed: {e}")
        return False


def show_next_steps():
    """Display next steps for the user"""
    print_header("🎉 SETUP COMPLETE!")
    
    print("""
  Your Sign Language RAG Model is ready to use!

  🚀 Quick Start Options:

  1. Web Interface (Recommended):
     $ streamlit run app.py
     
     Then open: http://localhost:8501

  2. Interactive Demo:
     $ python quick_start.py

  3. Python API:
     $ python
     >>> from rag_engine import get_rag_engine
     >>> rag = get_rag_engine()
     >>> result = rag.retrieve_signs("Thank you to all")

  📚 Documentation:
     - README.md          - Project overview
     - USAGE_GUIDE.md     - Detailed usage instructions
     
  💡 Example Searches:
     - "Thank you to all"
     - "Hello how are you"
     - "I love my family"
     - "Good morning"

  🤟 Happy Signing!
    """)


def main():
    """Main setup function"""
    print_header("🤟 SIGN LANGUAGE RAG MODEL - SETUP")
    
    print("""
  This script will:
  1. Check Python version
  2. Install required dependencies
  3. Create necessary directories
  4. Initialize the vector database with sample signs
  5. Run tests to verify installation
    """)
    
    try:
        response = input("\n  Continue with setup? (yes/no): ").strip().lower()
        if response not in ['yes', 'y']:
            print("\n  Setup cancelled.")
            return
    except KeyboardInterrupt:
        print("\n\n  Setup cancelled.")
        return
    
    # Run setup steps
    steps = [
        ("Python Version Check", check_python_version),
        ("Install Dependencies", install_dependencies),
        ("Create Directories", create_directories),
        ("Initialize Database", initialize_database),
        ("Run Tests", run_tests),
    ]
    
    failed_steps = []
    
    for step_name, step_func in steps:
        try:
            if not step_func():
                failed_steps.append(step_name)
        except Exception as e:
            print(f"\n  ❌ Error in {step_name}: {e}")
            failed_steps.append(step_name)
    
    # Summary
    print_header("📊 SETUP SUMMARY")
    
    if not failed_steps:
        print("\n  ✅ All steps completed successfully!")
        show_next_steps()
    else:
        print(f"\n  ⚠️  Setup completed with {len(failed_steps)} issue(s):")
        for step in failed_steps:
            print(f"     - {step}")
        
        print("\n  You may still be able to use the system.")
        print("  Check error messages above for details.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  Setup interrupted by user.")
    except Exception as e:
        print(f"\n  ❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()


