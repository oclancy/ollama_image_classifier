"""
FastAPI server for image classification.
"""

import logging
from typing import Optional
from pathlib import Path
import tempfile
import shutil
import os
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from .image_classifier import ImageClassifier

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Image Classifier API",
    description="Object classification API using Ollama vision models",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global classifier instance
classifier: Optional[ImageClassifier] = None


@app.on_event("startup")
async def startup_event():
    """Initialize classifier on startup."""
    global classifier
    try:
        logger.info("Initializing Image Classifier...")
        classifier = ImageClassifier(host=os.getenv("OLLAMA_HOST", "http://localhost:11434"))

        
        # Check dependencies
        deps = classifier.check_dependencies()
        if not deps['ollama_running']:
            logger.error("Ollama is not running!")
            raise RuntimeError("Ollama server is not available")
        
        if not deps['model_available']:
            logger.warning("Model not available, attempting to pull...")
            classifier.ollama_client.pull_model()
        
        logger.info("Image Classifier initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize classifier: {e}")
        raise


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Image Classifier API",
        "version": "1.0.0",
        "endpoints": {
            "classify": "/classify",
            "health": "/health",
            "models": "/models"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    if classifier is None:
        raise HTTPException(status_code=503, detail="Classifier not initialized")
    
    deps = classifier.check_dependencies()
    
    return {
        "status": "healthy" if deps['ollama_running'] else "unhealthy",
        "ollama_running": deps['ollama_running'],
        "model_available": deps['model_available'],
        "model": classifier.ollama_client.model
    }


@app.get("/models")
async def list_models():
    """List available models."""
    if classifier is None:
        raise HTTPException(status_code=503, detail="Classifier not initialized")
    
    try:
        models = classifier.ollama_client.client.list()
        return {
            "models": [
                {
                    "name": model['name'],
                    "size": model.get('size', 0),
                    "modified": model.get('modified_at', '')
                }
                for model in models.get('models', [])
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/classify")
async def classify_image(
    file: UploadFile = File(...),
    model: Optional[str] = Form(None),
    preprocess: bool = Form(True)
):
    """
    Classify objects in an uploaded image.
    
    Args:
        file: Image file to classify
        model: Optional model override
        preprocess: Whether to preprocess the image
        
    Returns:
        Classification results as JSON
    """
    if classifier is None:
        raise HTTPException(status_code=503, detail="Classifier not initialized")
    
    # Validate file type
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(
            status_code=400,
            detail="File must be an image"
        )
    
    # Create temporary file
    temp_dir = tempfile.mkdtemp()
    temp_path = Path(temp_dir) / file.filename
    
    try:
        # Save uploaded file
        with open(temp_path, 'wb') as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"Processing image: {file.filename}")
        
        # Override model if specified
        if model:
            original_model = classifier.ollama_client.model
            classifier.ollama_client.model = model
        
        # Classify image
        result = classifier.classify_image(str(temp_path), preprocess=preprocess)
        
        # Restore original model
        if model:
            classifier.ollama_client.model = original_model
        
        # Update image path in result to show original filename
        result['image_path'] = file.filename
        
        return JSONResponse(content=result)
        
    except Exception as e:
        logger.error(f"Error processing image: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # Cleanup temporary files
        try:
            shutil.rmtree(temp_dir)
        except Exception as e:
            logger.warning(f"Error cleaning up temp files: {e}")


@app.post("/classify-url")
async def classify_from_url(
    url: str = Form(...),
    model: Optional[str] = Form(None)
):
    """
    Classify objects in an image from a URL.
    
    Args:
        url: URL of the image
        model: Optional model override
        
    Returns:
        Classification results as JSON
    """
    # This would require additional implementation to download from URL
    raise HTTPException(
        status_code=501,
        detail="URL classification not yet implemented"
    )


def start_server(
    host: str = "0.0.0.0",
    port: int = 8000,
    reload: bool = False
):
    """
    Start the FastAPI server.
    
    Args:
        host: Host to bind to
        port: Port to bind to
        reload: Enable auto-reload
    """
    uvicorn.run(
        "src.api:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )


if __name__ == "__main__":
    start_server()
