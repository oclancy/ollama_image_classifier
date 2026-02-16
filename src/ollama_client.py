"""
Ollama API client for vision model interactions.
"""

import base64
import logging
from typing import Dict, Any, Optional
import ollama
from pathlib import Path

logger = logging.getLogger(__name__)


class OllamaClient:
    """Client for interacting with Ollama vision models."""
    
    def __init__(
        self,
        host: str = "http://localhost:11434",
        model: str = "llava",
        timeout: int = 120
    ):
        """
        Initialize the Ollama client.
        
        Args:
            host: Ollama server URL
            model: Vision model name
            timeout: Request timeout in seconds
        """
        self.host = host
        self.model = model
        self.timeout = timeout
        self.client = ollama.Client(host=host)
        
    def encode_image(self, image_path: str) -> str:
        """
        Encode image to base64 string.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Base64 encoded image string
        """
        try:
            with open(image_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            logger.error(f"Error encoding image: {e}")
            raise
    
    def generate_vision_response(
        self,
        image_path: str,
        prompt: str,
        temperature: float = 0.2,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate a response from the vision model.
        
        Args:
            image_path: Path to the image file
            prompt: Text prompt for the model
            temperature: Model temperature (0.0 to 1.0)
            **kwargs: Additional parameters for the model
            
        Returns:
            Model response dictionary
        """
        try:
            logger.info(f"Generating vision response for image: {image_path}")
            
            # Use Ollama's chat API with vision support
            response = self.client.chat(
                model=self.model,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt,
                        'images': [image_path]
                    }
                ],
                options={
                    'temperature': temperature,
                    **kwargs
                }
            )
            
            logger.info("Successfully generated vision response")
            return response
            
        except Exception as e:
            logger.error(f"Error generating vision response: {e}")
            raise
    
    def classify_objects(self, image_path: str) -> Dict[str, Any]:
        """
        Classify objects in an image with detailed information.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Classification results
        """
        prompt = """Analyze this image and identify all objects present. For each object, provide:
1. The object name/type
2. A confidence score (0.0 to 1.0) indicating how certain you are
3. The approximate location in the image (x, y coordinates and width, height as percentages of image dimensions)
4. A brief description

Format your response as a JSON object with this structure:
{
  "objects": [
    {
      "name": "object_name",
      "confidence": 0.95,
      "region": {
        "x_percent": 25,
        "y_percent": 30,
        "width_percent": 20,
        "height_percent": 25
      },
      "description": "Brief description"
    }
  ],
  "summary": "Overall scene description"
}

Respond ONLY with valid JSON, no additional text."""

        return self.generate_vision_response(image_path, prompt)
    
    def check_model_availability(self) -> bool:
        """
        Check if the specified model is available.
        
        Returns:
            True if model is available, False otherwise
        """
        try:
            models = self.client.list()
            available_models = [model['name'] for model in models.get('models', [])]
            
            # Check for exact match or partial match
            is_available = any(
                self.model in model_name or model_name.startswith(self.model)
                for model_name in available_models
            )
            
            if not is_available:
                logger.warning(
                    f"Model '{self.model}' not found. Available models: {available_models}"
                )
            
            return is_available
            
        except Exception as e:
            logger.error(f"Error checking model availability: {e}")
            return False
    
    def pull_model(self) -> bool:
        """
        Pull the specified model if not available.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Pulling model: {self.model}")
            self.client.pull(self.model)
            logger.info(f"Successfully pulled model: {self.model}")
            return True
        except Exception as e:
            logger.error(f"Error pulling model: {e}")
            return False
