# Image Classifier with Ollama

A Python-based image classification system that uses Ollama to host computer vision AI models for object detection and classification.

## Features

- 🖼️ Image classification using Ollama vision models (LLaVA, Bakllava, etc.)
- 📦 JSON output with object classifications, detection regions, and confidence scores
- 🔌 RESTful API for easy integration
- 🎯 Support for multiple image formats (JPEG, PNG, WebP, etc.)
- 📊 Batch processing capabilities
- 🔧 Configurable model selection

## Prerequisites

- Python 3.8+
- Ollama installed and running locally
- A vision model pulled in Ollama (e.g., `ollama pull llava`)

## Installation

1. Clone this repository:
```bash
cd c:\Users\olive\source\repos\image_classifier
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Pull a vision model in Ollama:
```bash
ollama pull llava
# or
ollama pull bakllava
```

## Usage

### Command Line Interface

Classify a single image:
```bash
python src/classifier.py --image path/to/image.jpg
```

Classify with a specific model:
```bash
python src/classifier.py --image path/to/image.jpg --model llava:13b
```

### API Server

Start the FastAPI server:
```bash
python src/api.py
```

Then send requests:
```bash
curl -X POST "http://localhost:8000/classify" \
  -F "file=@path/to/image.jpg"
```

### Python Module

```python
from src.image_classifier import ImageClassifier

classifier = ImageClassifier(model="llava")
result = classifier.classify_image("path/to/image.jpg")
print(result)
```

## Output Format

The classifier returns JSON in the following format:

```json
{
  "status": "success",
  "image_path": "path/to/image.jpg",
  "model": "llava",
  "timestamp": "2026-01-24T17:49:39Z",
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
    },
    {
      "object": "tree",
      "confidence": 0.87,
      "region": {
        "x": 400,
        "y": 50,
        "width": 150,
        "height": 300
      },
      "description": "A large oak tree in the background"
    }
  ],
  "summary": "The image contains a dog and a tree in an outdoor setting"
}
```

## Configuration

Edit `config.yaml` to customize:
- Default model
- API host and port
- Confidence threshold
- Maximum image size
- Output format options

## Project Structure

```
image_classifier/
├── src/
│   ├── __init__.py
│   ├── image_classifier.py    # Core classification logic
│   ├── ollama_client.py       # Ollama API client
│   ├── image_processor.py     # Image preprocessing
│   ├── response_parser.py     # Parse model responses
│   ├── api.py                 # FastAPI server
│   └── classifier.py          # CLI interface
├── tests/
│   ├── __init__.py
│   ├── test_classifier.py
│   └── test_api.py
├── examples/
│   ├── sample_images/
│   └── example_usage.py
├── config.yaml
├── requirements.txt
└── README.md
```

## License

MIT License
