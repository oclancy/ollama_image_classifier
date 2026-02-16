# Quick Start Guide

## Prerequisites

Before running the image classifier, ensure you have:

1. **Python 3.8 or higher** installed
2. **Ollama** installed and running

## Step 1: Install Ollama

If you haven't installed Ollama yet:

### Windows
Download and install from: https://ollama.ai/download

### Verify Installation
```powershell
ollama --version
```

## Step 2: Start Ollama Server

```powershell
ollama serve
```

Leave this terminal running.

## Step 3: Pull a Vision Model

In a new terminal:

```powershell
# Pull the LLaVA model (recommended, ~4.5GB)
ollama pull llava

# Or pull a smaller/larger variant:
# ollama pull llava:7b
# ollama pull llava:13b
# ollama pull bakllava
```

## Step 4: Install Python Dependencies

```powershell
cd c:\Users\olive\source\repos\image_classifier
pip install -r requirements.txt
```

## Step 5: Test the Classifier

### Option A: Command Line

```powershell
# Setup and verify
python -m src.classifier setup

# Classify a single image
python -m src.classifier classify --image examples/sample_images/test_image.jpg

# Batch process a directory
python -m src.classifier batch --directory examples/sample_images
```

### Option B: Python Script

```powershell
python examples/example_usage.py
```

### Option C: API Server

```powershell
# Start the server
python -m src.api

# In another terminal, test with curl:
curl -X POST "http://localhost:8000/classify" -F "file=@examples/sample_images/test_image.jpg"
```

## Troubleshooting

### "Ollama is not running"
- Make sure `ollama serve` is running in a terminal
- Check if Ollama is accessible at http://localhost:11434

### "Model not found"
- Run `ollama pull llava` to download the model
- Or use the setup command: `python -m src.classifier setup`

### "Module not found"
- Make sure you're in the project directory
- Install dependencies: `pip install -r requirements.txt`

### Image not found
- Add your test images to `examples/sample_images/`
- Supported formats: JPG, JPEG, PNG, WebP, BMP

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Customize settings in `config.yaml`
- Check out `examples/example_usage.py` for code examples
- Run tests: `pytest tests/`

## Example Output

```json
{
  "status": "success",
  "image_path": "test_image.jpg",
  "model": "llava",
  "classifications": [
    {
      "object": "dog",
      "confidence": 0.95,
      "region": {
        "x": 100,
        "y": 150,
        "width": 200,
        "height": 250
      },
      "description": "A golden retriever sitting on grass"
    }
  ],
  "summary": "The image contains a dog in an outdoor setting",
  "total_objects": 1
}
```
