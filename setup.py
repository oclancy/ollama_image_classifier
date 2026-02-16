"""
Setup script for Image Classifier.
Checks dependencies and helps with initial setup.
"""

import sys
import subprocess
import shutil
from pathlib import Path


def check_python_version():
    """Check if Python version is adequate."""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} - Too old")
        print("  Please install Python 3.8 or higher")
        return False


def check_ollama_installed():
    """Check if Ollama is installed."""
    print("\nChecking Ollama installation...")
    if shutil.which("ollama"):
        try:
            result = subprocess.run(
                ["ollama", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                print(f"✓ Ollama installed - {result.stdout.strip()}")
                return True
        except Exception as e:
            print(f"✗ Error checking Ollama: {e}")
    
    print("✗ Ollama not found")
    print("  Download from: https://ollama.ai/download")
    return False


def check_ollama_running():
    """Check if Ollama server is running."""
    print("\nChecking Ollama server...")
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            print("✓ Ollama server is running")
            return True
    except Exception:
        pass
    
    print("✗ Ollama server not running")
    print("  Start with: ollama serve")
    return False


def check_model_available():
    """Check if a vision model is available."""
    print("\nChecking for vision models...")
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            output = result.stdout.lower()
            if "llava" in output or "bakllava" in output:
                print("✓ Vision model found")
                print(f"\n{result.stdout}")
                return True
    except Exception as e:
        print(f"✗ Error checking models: {e}")
    
    print("✗ No vision model found")
    print("  Install with: ollama pull llava")
    return False


def install_dependencies():
    """Install Python dependencies."""
    print("\nInstalling Python dependencies...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✓ Dependencies installed successfully")
            return True
        else:
            print(f"✗ Error installing dependencies:\n{result.stderr}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def create_directories():
    """Create necessary directories."""
    print("\nCreating directories...")
    dirs = [
        "logs",
        "examples/sample_images"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    print("✓ Directories created")
    return True


def main():
    """Main setup function."""
    print("=" * 60)
    print("Image Classifier Setup")
    print("=" * 60)
    
    checks = {
        "Python version": check_python_version(),
        "Ollama installed": check_ollama_installed(),
        "Ollama running": check_ollama_running(),
        "Vision model": check_model_available(),
    }
    
    # Create directories
    create_directories()
    
    # Install dependencies if Python is OK
    if checks["Python version"]:
        checks["Dependencies"] = install_dependencies()
    
    # Summary
    print("\n" + "=" * 60)
    print("Setup Summary")
    print("=" * 60)
    
    all_ok = True
    for check, status in checks.items():
        symbol = "✓" if status else "✗"
        print(f"{symbol} {check}")
        if not status:
            all_ok = False
    
    print("\n" + "=" * 60)
    
    if all_ok:
        print("✓ Setup complete! You're ready to use the classifier.")
        print("\nQuick start:")
        print("  python -m src.classifier classify --image path/to/image.jpg")
        print("\nOr start the API server:")
        print("  python -m src.api")
    else:
        print("✗ Setup incomplete. Please address the issues above.")
        print("\nFor help, see QUICKSTART.md")
    
    print("=" * 60)


if __name__ == "__main__":
    main()
