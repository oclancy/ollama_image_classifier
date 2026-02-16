# 🚀 Getting Started with Image Classifier

Welcome! This guide will help you get the Image Classifier up and running in minutes.

## 📋 What You'll Need

- ✅ Windows 10/11 (or Linux/macOS)
- ✅ Python 3.8 or higher
- ✅ ~5GB free disk space (for Ollama + model)
- ✅ Internet connection (for initial setup)

## 🎯 Quick Start (5 Minutes)

### Step 1: Install Ollama

1. Download Ollama from: **https://ollama.ai/download**
2. Run the installer
3. Verify installation:
   ```powershell
   ollama --version
   ```

### Step 2: Start Ollama & Pull Model

Open a terminal and run:
```powershell
# Start Ollama server (keep this running)
ollama serve
```

In a **new terminal**, pull the vision model:
```powershell
# Pull LLaVA model (~4.5GB, takes 2-5 minutes)
ollama pull llava
```

### Step 3: Install Python Dependencies

```powershell
cd c:\Users\olive\source\repos\image_classifier
pip install -r requirements.txt
```

### Step 4: Verify Setup

```powershell
python setup.py
```

You should see all checks pass ✓

### Step 5: Test It!

```powershell
# Classify the sample image
python -m src.classifier classify --image examples/sample_images/test_image.jpg
```

🎉 **Success!** You should see a beautiful table with detected objects!

---

## 💡 What Can You Do?

### 1️⃣ Classify Your Own Images

```powershell
# Single image
python -m src.classifier classify --image path/to/your/image.jpg

# Save results to file
python -m src.classifier classify --image photo.jpg --output results.json
```

### 2️⃣ Batch Process Multiple Images

```powershell
# Process all JPGs in a directory
python -m src.classifier batch --directory path/to/images --pattern "*.jpg"
```

### 3️⃣ Use the API Server

Start the server:
```powershell
python -m src.api
```

Then open your browser to: **http://localhost:8000**

Test with curl:
```powershell
curl -X POST "http://localhost:8000/classify" -F "file=@image.jpg"
```

### 4️⃣ Use in Your Python Code

```python
from src.image_classifier import ImageClassifier

# Initialize
classifier = ImageClassifier()

# Classify
result = classifier.classify_image("photo.jpg")

# Print results
print(f"Found {result['total_objects']} objects:")
for obj in result['classifications']:
    print(f"  - {obj['object']}: {obj['confidence']:.0%}")
```

---

## 📊 Understanding the Output

The classifier returns JSON with this structure:

```json
{
  "status": "success",
  "total_objects": 3,
  "classifications": [
    {
      "object": "dog",           // What was detected
      "confidence": 0.95,         // How confident (0-1)
      "region": {                 // Where in the image
        "x": 100,                 // Pixels from left
        "y": 150,                 // Pixels from top
        "width": 200,             // Width in pixels
        "height": 250             // Height in pixels
      },
      "description": "A golden retriever..."
    }
  ],
  "summary": "Overall scene description"
}
```

---

## 🎨 Customize It

### Change Confidence Threshold

Edit `config.yaml`:
```yaml
classification:
  confidence_threshold: 0.7  # Only show objects with >70% confidence
```

### Use Different Model

```powershell
# Pull a different model
ollama pull bakllava

# Use it
python -m src.classifier classify --image photo.jpg --model bakllava
```

### Adjust Image Size

Edit `config.yaml`:
```yaml
image:
  max_size: 1024  # Smaller = faster, but less accurate
```

---

## 🐛 Troubleshooting

### ❌ "Ollama is not running"

**Solution:**
```powershell
# Start Ollama in a terminal
ollama serve
```

### ❌ "Model not found"

**Solution:**
```powershell
# Pull the model
ollama pull llava

# Verify
ollama list
```

### ❌ "Module not found: ollama"

**Solution:**
```powershell
# Install dependencies
pip install -r requirements.txt
```

### ❌ Image classification is slow

**Solutions:**
- Use smaller images (auto-resized to 2048px by default)
- Use a smaller model: `ollama pull llava:7b`
- Check if you have GPU support enabled

### ❌ "Cannot find image file"

**Solution:**
- Use absolute path: `C:\Users\...\image.jpg`
- Or relative path from project root
- Check file extension is supported (jpg, png, webp, bmp)

---

## 📚 Next Steps

### Learn More
- 📖 Read the full [README.md](README.md)
- 🔌 Check [API_DOCS.md](API_DOCS.md) for API details
- 🐳 See [DOCKER.md](DOCKER.md) for Docker deployment
- 📊 View [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for architecture

### Try Advanced Features

1. **Batch Processing**
   ```powershell
   python -m src.classifier batch --directory photos/
   ```

2. **Custom Configuration**
   ```python
   classifier = ImageClassifier(
       model="llava:13b",
       config_path="custom_config.yaml"
   )
   ```

3. **API Integration**
   ```javascript
   // Use in web app
   const formData = new FormData();
   formData.append('file', imageFile);
   
   fetch('http://localhost:8000/classify', {
     method: 'POST',
     body: formData
   }).then(r => r.json()).then(console.log);
   ```

### Deploy It

- 🐳 **Docker**: `docker-compose up -d`
- ☁️ **Cloud**: Deploy to AWS, GCP, or Azure
- 🌐 **Web UI**: Build a frontend with React/Vue

---

## 🎓 Example Use Cases

### 1. Photo Organization
Automatically tag and categorize your photo library

### 2. E-commerce
Detect products in images for inventory management

### 3. Security
Identify objects in surveillance footage

### 4. Accessibility
Generate descriptions for visually impaired users

### 5. Content Moderation
Detect inappropriate content in user uploads

---

## 💬 Need Help?

1. Check the troubleshooting section above
2. Review the documentation files
3. Run the setup script: `python setup.py`
4. Check Ollama status: `ollama list`

---

## 🎉 You're Ready!

You now have a fully functional AI-powered image classifier!

**Quick Commands Reference:**
```powershell
# Classify image
python -m src.classifier classify --image photo.jpg

# Batch process
python -m src.classifier batch --directory photos/

# Start API
python -m src.api

# Run tests
pytest tests/

# Check setup
python setup.py
```

**Happy Classifying! 🚀**
