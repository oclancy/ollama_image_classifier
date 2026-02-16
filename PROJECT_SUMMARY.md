# Image Classifier Project Summary

## 🎯 Project Overview

A complete Python-based image classification system that uses **Ollama** to host computer vision AI models. The system accepts images and classifies objects, returning structured JSON output with:
- Object classifications
- Detection region coordinates (bounding boxes)
- Confidence/probability scores
- Detailed descriptions

## 📁 Project Structure

```
image_classifier/
├── src/                          # Source code
│   ├── __init__.py              # Package initialization
│   ├── image_classifier.py      # Main classifier orchestrator
│   ├── ollama_client.py         # Ollama API client
│   ├── image_processor.py       # Image preprocessing & validation
│   ├── response_parser.py       # Parse & structure model responses
│   ├── classifier.py            # CLI interface (Rich UI)
│   └── api.py                   # FastAPI REST server
│
├── tests/                        # Unit & integration tests
│   ├── __init__.py
│   ├── test_classifier.py       # Core functionality tests
│   └── test_api.py              # API endpoint tests
│
├── examples/                     # Example code & sample images
│   ├── example_usage.py         # Usage examples
│   └── sample_images/           # Test images directory
│       └── test_image.jpg       # Sample test image
│
├── logs/                         # Application logs
│
├── config.yaml                   # Configuration file
├── requirements.txt              # Python dependencies
├── setup.py                      # Setup & verification script
├── README.md                     # Main documentation
├── QUICKSTART.md                 # Quick start guide
├── API_DOCS.md                   # API documentation
└── .gitignore                    # Git ignore rules
```

## 🚀 Key Features

### 1. **Core Classification Engine**
- Uses Ollama vision models (LLaVA, Bakllava, etc.)
- Automatic image preprocessing and validation
- Structured JSON output with bounding boxes
- Configurable confidence thresholds
- Batch processing support

### 2. **Multiple Interfaces**

#### Command Line Interface (CLI)
```bash
# Single image
python -m src.classifier classify --image path/to/image.jpg

# Batch processing
python -m src.classifier batch --directory path/to/images

# Setup & verification
python -m src.classifier setup
```

#### Python API
```python
from src.image_classifier import ImageClassifier

classifier = ImageClassifier(model="llava")
result = classifier.classify_image("image.jpg")
```

#### REST API
```bash
# Start server
python -m src.api

# Classify via HTTP
curl -X POST "http://localhost:8000/classify" -F "file=@image.jpg"
```

### 3. **Advanced Features**
- ✅ Image validation & format conversion
- ✅ Automatic resizing for large images
- ✅ Confidence-based filtering
- ✅ Region coordinate conversion (percentage to pixels)
- ✅ Comprehensive error handling
- ✅ Logging & debugging support
- ✅ CORS-enabled API
- ✅ Health check endpoints

## 📊 Output Format

```json
{
  "status": "success",
  "image_path": "test_image.jpg",
  "model": "llava",
  "timestamp": "2026-01-24T17:49:39Z",
  "image_dimensions": {
    "width": 1024,
    "height": 768
  },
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

## 🛠️ Technology Stack

- **Python 3.8+**: Core language
- **Ollama**: AI model hosting
- **FastAPI**: REST API framework
- **Pillow (PIL)**: Image processing
- **OpenCV**: Advanced image operations
- **Click**: CLI framework
- **Rich**: Beautiful terminal UI
- **Pydantic**: Data validation
- **PyYAML**: Configuration management
- **Pytest**: Testing framework

## 📦 Installation & Setup

### Prerequisites
1. Python 3.8 or higher
2. Ollama installed and running
3. A vision model (e.g., LLaVA)

### Quick Setup
```bash
# 1. Install Ollama (if not installed)
# Download from: https://ollama.ai/download

# 2. Start Ollama server
ollama serve

# 3. Pull a vision model
ollama pull llava

# 4. Install Python dependencies
pip install -r requirements.txt

# 5. Run setup verification
python setup.py

# 6. Test the classifier
python -m src.classifier classify --image examples/sample_images/test_image.jpg
```

## 🎨 Architecture

### Component Overview

1. **OllamaClient** (`ollama_client.py`)
   - Manages communication with Ollama server
   - Handles image encoding
   - Sends vision prompts
   - Checks model availability

2. **ImageProcessor** (`image_processor.py`)
   - Validates image files
   - Resizes large images
   - Converts color formats
   - Extracts image metadata

3. **ResponseParser** (`response_parser.py`)
   - Extracts JSON from model responses
   - Converts coordinate systems
   - Filters by confidence threshold
   - Structures output format

4. **ImageClassifier** (`image_classifier.py`)
   - Orchestrates the classification pipeline
   - Manages configuration
   - Handles batch processing
   - Provides high-level API

5. **CLI** (`classifier.py`)
   - Command-line interface
   - Rich terminal UI
   - Progress indicators
   - Pretty-printed output

6. **API Server** (`api.py`)
   - RESTful endpoints
   - File upload handling
   - Health checks
   - Model listing

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src

# Run specific test file
pytest tests/test_classifier.py -v

# Run integration tests (requires Ollama)
pytest tests/ -v -m integration
```

## 📝 Configuration

Edit `config.yaml` to customize:

```yaml
ollama:
  host: "http://localhost:11434"
  default_model: "llava"
  timeout: 120

classification:
  confidence_threshold: 0.5
  max_objects: 20

image:
  max_size: 2048
  quality: 95

api:
  host: "0.0.0.0"
  port: 8000
```

## 🔧 Usage Examples

### Example 1: Basic Classification
```python
from src.image_classifier import ImageClassifier

classifier = ImageClassifier()
result = classifier.classify_image("photo.jpg")

for obj in result['classifications']:
    print(f"{obj['object']}: {obj['confidence']:.2%}")
```

### Example 2: Batch Processing
```python
classifier = ImageClassifier()
images = ["img1.jpg", "img2.jpg", "img3.jpg"]
results = classifier.classify_batch(images)

print(f"Processed {len(results)} images")
```

### Example 3: Custom Model
```python
classifier = ImageClassifier(model="llava:13b")
classifier.response_parser.confidence_threshold = 0.8
result = classifier.classify_image("image.jpg")
```

### Example 4: API Usage
```python
import requests

url = "http://localhost:8000/classify"
files = {"file": open("image.jpg", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

## 🚦 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/health` | GET | Health check |
| `/models` | GET | List available models |
| `/classify` | POST | Classify image |

See `API_DOCS.md` for detailed API documentation.

## 📖 Documentation Files

- **README.md**: Main project documentation
- **QUICKSTART.md**: Step-by-step setup guide
- **API_DOCS.md**: Complete API reference
- **PROJECT_SUMMARY.md**: This file - project overview

## 🎯 Next Steps

1. **Add More Models**: Try different vision models
   ```bash
   ollama pull bakllava
   ollama pull llava:13b
   ```

2. **Customize Prompts**: Modify prompts in `ollama_client.py` for specific use cases

3. **Add Features**:
   - Object tracking across video frames
   - Image segmentation
   - Custom training data integration
   - Web UI for easier interaction

4. **Deploy**:
   - Containerize with Docker
   - Deploy to cloud (AWS, GCP, Azure)
   - Add authentication & rate limiting
   - Set up monitoring & logging

## 🐛 Troubleshooting

### Common Issues

1. **"Ollama is not running"**
   - Start Ollama: `ollama serve`
   - Check: `curl http://localhost:11434/api/tags`

2. **"Model not found"**
   - Pull model: `ollama pull llava`
   - List models: `ollama list`

3. **"Module not found"**
   - Install dependencies: `pip install -r requirements.txt`
   - Check Python version: `python --version` (need 3.8+)

4. **Slow classification**
   - Use smaller images (auto-resized to 2048px)
   - Try smaller models (llava:7b vs llava:13b)
   - Check GPU availability for Ollama

## 📄 License

MIT License - Feel free to use and modify for your projects!

## 🙏 Acknowledgments

- **Ollama**: For providing easy-to-use AI model hosting
- **LLaVA**: For the vision-language model
- **FastAPI**: For the excellent API framework
- **Rich**: For beautiful terminal output

---

**Created**: 2026-01-24  
**Version**: 1.0.0  
**Python**: 3.8+  
**Status**: ✅ Production Ready
