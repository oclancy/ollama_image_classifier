# API Documentation

## Base URL
```
http://localhost:8000
```

## Endpoints

### 1. Root Endpoint
Get API information.

**Endpoint:** `GET /`

**Response:**
```json
{
  "message": "Image Classifier API",
  "version": "1.0.0",
  "endpoints": {
    "classify": "/classify",
    "health": "/health",
    "models": "/models"
  }
}
```

---

### 2. Health Check
Check API and Ollama server status.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "ollama_running": true,
  "model_available": true,
  "model": "llava"
}
```

---

### 3. List Models
Get available Ollama models.

**Endpoint:** `GET /models`

**Response:**
```json
{
  "models": [
    {
      "name": "llava:latest",
      "size": 4733363377,
      "modified": "2024-01-20T10:30:00Z"
    }
  ]
}
```

---

### 4. Classify Image
Classify objects in an uploaded image.

**Endpoint:** `POST /classify`

**Parameters:**
- `file` (required): Image file (multipart/form-data)
- `model` (optional): Model name to use (default: from config)
- `preprocess` (optional): Whether to preprocess image (default: true)

**Example Request (curl):**
```bash
curl -X POST "http://localhost:8000/classify" \
  -F "file=@path/to/image.jpg" \
  -F "model=llava" \
  -F "preprocess=true"
```

**Example Request (Python):**
```python
import requests

url = "http://localhost:8000/classify"
files = {"file": open("image.jpg", "rb")}
data = {"model": "llava", "preprocess": "true"}

response = requests.post(url, files=files, data=data)
print(response.json())
```

**Example Request (JavaScript):**
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('model', 'llava');

fetch('http://localhost:8000/classify', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));
```

**Response:**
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
    },
    {
      "object": "ball",
      "confidence": 0.82,
      "region": {
        "x": 250,
        "y": 400,
        "width": 50,
        "height": 50
      },
      "description": "A red ball on the ground"
    }
  ],
  "summary": "The image contains a dog, tree, and ball in an outdoor setting with a blue sky",
  "total_objects": 3
}
```

**Error Response:**
```json
{
  "status": "error",
  "error": "Error message here",
  "image_path": "test_image.jpg",
  "classifications": [],
  "total_objects": 0
}
```

---

## Response Fields

### Classification Object
| Field | Type | Description |
|-------|------|-------------|
| `object` | string | Name/type of the detected object |
| `confidence` | float | Confidence score (0.0 to 1.0) |
| `region` | object | Bounding box coordinates |
| `region.x` | integer | X coordinate (pixels from left) |
| `region.y` | integer | Y coordinate (pixels from top) |
| `region.width` | integer | Width in pixels |
| `region.height` | integer | Height in pixels |
| `description` | string | Brief description of the object |

### Main Response
| Field | Type | Description |
|-------|------|-------------|
| `status` | string | "success", "error", or "partial_success" |
| `image_path` | string | Original image filename |
| `model` | string | Model used for classification |
| `timestamp` | string | ISO 8601 timestamp |
| `image_dimensions` | object | Image width and height |
| `classifications` | array | List of detected objects |
| `summary` | string | Overall scene description |
| `total_objects` | integer | Number of objects detected |
| `error` | string | Error message (if status is "error") |

---

## Status Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request (invalid file type, etc.) |
| 500 | Internal Server Error |
| 503 | Service Unavailable (Ollama not running) |

---

## Rate Limiting

Currently no rate limiting is implemented. For production use, consider adding rate limiting middleware.

---

## CORS

CORS is enabled for all origins by default. Modify `src/api.py` to restrict origins in production.

---

## Starting the Server

### Development Mode (with auto-reload)
```bash
uvicorn src.api:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode
```bash
python -m src.api
```

### Custom Configuration
```python
from src.api import start_server

start_server(host="0.0.0.0", port=8080, reload=False)
```

---

## Testing the API

### Using curl
```bash
# Health check
curl http://localhost:8000/health

# Classify image
curl -X POST "http://localhost:8000/classify" \
  -F "file=@test.jpg"
```

### Using Python requests
```python
import requests

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())

# Classify image
with open("test.jpg", "rb") as f:
    files = {"file": f}
    response = requests.post("http://localhost:8000/classify", files=files)
    print(response.json())
```

### Using Postman
1. Create a new POST request to `http://localhost:8000/classify`
2. Go to Body → form-data
3. Add a key named `file` with type `File`
4. Select your image file
5. Send the request

---

## Error Handling

The API returns structured error responses:

```json
{
  "detail": "Error message describing what went wrong"
}
```

Common errors:
- **File must be an image**: Uploaded file is not a valid image
- **Classifier not initialized**: Server startup failed
- **Ollama server is not available**: Ollama is not running
- **Model not found**: Specified model is not available
