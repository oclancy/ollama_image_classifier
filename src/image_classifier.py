"""
Main image classification module.
"""

import logging
from pathlib import Path
from typing import Dict, Any, Optional
import yaml

from .ollama_client import OllamaClient
from .image_processor import ImageProcessor
from .response_parser import ResponseParser

logger = logging.getLogger(__name__)


class ImageClassifier:
    """Main image classification class that orchestrates the classification process."""
    
    def __init__(
        self,
        config_path: Optional[str] = None,
        model: Optional[str] = None,
        host: Optional[str] = None
    ):
        """
        Initialize the image classifier.
        
        Args:
            config_path: Path to configuration file
            model: Override model from config
            host: Override Ollama host from config
        """
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Initialize components
        ollama_config = self.config.get('ollama', {})
        self.ollama_client = OllamaClient(
            host=host or ollama_config.get('host', 'http://localhost:11434'),
            model=model or ollama_config.get('default_model', 'llava'),
            timeout=ollama_config.get('timeout', 120)
        )
        
        image_config = self.config.get('image', {})
        self.image_processor = ImageProcessor(
            max_size=image_config.get('max_size', 2048),
            supported_formats=image_config.get('supported_formats'),
            quality=image_config.get('quality', 95)
        )
        
        classification_config = self.config.get('classification', {})
        self.response_parser = ResponseParser(
            confidence_threshold=classification_config.get('confidence_threshold', 0.5)
        )
        
        # Setup logging
        self._setup_logging()
        
        logger.info(f"ImageClassifier initialized with model: {self.ollama_client.model}")
    
    def _load_config(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Load configuration from YAML file.
        
        Args:
            config_path: Path to config file
            
        Returns:
            Configuration dictionary
        """
        if config_path is None:
            # Try to find config.yaml in project root
            current_dir = Path(__file__).parent.parent
            config_path = current_dir / 'config.yaml'
        
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
                logger.info(f"Loaded configuration from: {config_path}")
                return config
        except Exception as e:
            logger.warning(f"Could not load config file: {e}. Using defaults.")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            'ollama': {
                'host': 'http://localhost:11434',
                'default_model': 'llava',
                'timeout': 120
            },
            'image': {
                'max_size': 2048,
                'supported_formats': ['jpg', 'jpeg', 'png', 'webp', 'bmp'],
                'quality': 95
            },
            'classification': {
                'confidence_threshold': 0.5,
                'max_objects': 20
            },
            'logging': {
                'level': 'INFO'
            }
        }
    
    def _setup_logging(self):
        """Setup logging configuration."""
        logging_config = self.config.get('logging', {})
        log_level = logging_config.get('level', 'INFO')
        
        logging.basicConfig(
            level=getattr(logging, log_level),
            format=logging_config.get(
                'format',
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
        )
    
    def check_dependencies(self) -> Dict[str, bool]:
        """
        Check if all dependencies are available.
        
        Returns:
            Dictionary with dependency status
        """
        status = {
            'ollama_running': False,
            'model_available': False
        }
        
        try:
            status['model_available'] = self.ollama_client.check_model_availability()
            status['ollama_running'] = True
        except Exception as e:
            logger.error(f"Error checking dependencies: {e}")
        
        return status
    
    def classify_image(
        self,
        image_path: str,
        preprocess: bool = True
    ) -> Dict[str, Any]:
        """
        Classify objects in an image.
        
        Args:
            image_path: Path to the image file
            preprocess: Whether to preprocess the image
            
        Returns:
            Classification results as dictionary
        """
        try:
            logger.info(f"Starting classification for: {image_path}")
            
            # Preprocess image if requested
            processed_path = image_path
            if preprocess:
                success, processed_path = self.image_processor.preprocess_image(image_path)
                if not success:
                    return {
                        'status': 'error',
                        'error': 'Image preprocessing failed',
                        'image_path': image_path
                    }
            
            # Get image information
            image_info = self.image_processor.get_image_info(processed_path)
            
            # Classify objects using Ollama
            response = self.ollama_client.classify_objects(processed_path)
            
            # Parse and structure the response
            result = self.response_parser.parse_classification_response(
                response=response,
                image_path=image_path,
                image_width=image_info.get('width', 0),
                image_height=image_info.get('height', 0),
                model=self.ollama_client.model
            )
            
            logger.info("Classification completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error during classification: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'image_path': image_path,
                'classifications': [],
                'total_objects': 0
            }
    
    def classify_batch(
        self,
        image_paths: list,
        preprocess: bool = True
    ) -> list:
        """
        Classify multiple images.
        
        Args:
            image_paths: List of image paths
            preprocess: Whether to preprocess images
            
        Returns:
            List of classification results
        """
        results = []
        
        for image_path in image_paths:
            logger.info(f"Processing image {len(results) + 1}/{len(image_paths)}")
            result = self.classify_image(image_path, preprocess)
            results.append(result)
        
        logger.info(f"Batch classification completed: {len(results)} images")
        return results
    
    def get_formatted_output(
        self,
        result: Dict[str, Any],
        pretty: bool = True
    ) -> str:
        """
        Get formatted JSON output.
        
        Args:
            result: Classification result
            pretty: Whether to pretty-print
            
        Returns:
            Formatted JSON string
        """
        return self.response_parser.format_output(result, pretty)
