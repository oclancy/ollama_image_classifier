"""
Image preprocessing and validation utilities.
"""

import logging
from pathlib import Path
from typing import Tuple, Optional
from PIL import Image
import io

logger = logging.getLogger(__name__)


class ImageProcessor:
    """Handles image preprocessing and validation."""
    
    def __init__(
        self,
        max_size: int = 2048,
        supported_formats: Optional[list] = None,
        quality: int = 95
    ):
        """
        Initialize the image processor.
        
        Args:
            max_size: Maximum dimension in pixels
            supported_formats: List of supported image formats
            quality: JPEG quality for resized images
        """
        self.max_size = max_size
        self.supported_formats = supported_formats or [
            'jpg', 'jpeg', 'png', 'webp', 'bmp'
        ]
        self.quality = quality
    
    def validate_image(self, image_path: str) -> bool:
        """
        Validate if the image file is supported.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            True if valid, False otherwise
        """
        try:
            path = Path(image_path)
            
            # Check if file exists
            if not path.exists():
                logger.error(f"Image file not found: {image_path}")
                return False
            
            # Check file extension
            extension = path.suffix.lower().lstrip('.')
            if extension not in self.supported_formats:
                logger.error(
                    f"Unsupported format: {extension}. "
                    f"Supported formats: {self.supported_formats}"
                )
                return False
            
            # Try to open the image
            with Image.open(image_path) as img:
                img.verify()
            
            logger.info(f"Image validation successful: {image_path}")
            return True
            
        except Exception as e:
            logger.error(f"Image validation failed: {e}")
            return False
    
    def get_image_info(self, image_path: str) -> dict:
        """
        Get information about the image.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with image information
        """
        try:
            with Image.open(image_path) as img:
                return {
                    'width': img.width,
                    'height': img.height,
                    'format': img.format,
                    'mode': img.mode,
                    'size_bytes': Path(image_path).stat().st_size
                }
        except Exception as e:
            logger.error(f"Error getting image info: {e}")
            return {}
    
    def resize_image(
        self,
        image_path: str,
        output_path: Optional[str] = None
    ) -> str:
        """
        Resize image if it exceeds max_size while maintaining aspect ratio.
        
        Args:
            image_path: Path to the input image
            output_path: Path to save resized image (optional)
            
        Returns:
            Path to the processed image
        """
        try:
            with Image.open(image_path) as img:
                # Check if resizing is needed
                if max(img.width, img.height) <= self.max_size:
                    logger.info("Image size within limits, no resizing needed")
                    return image_path
                
                # Calculate new dimensions
                ratio = self.max_size / max(img.width, img.height)
                new_width = int(img.width * ratio)
                new_height = int(img.height * ratio)
                
                logger.info(
                    f"Resizing image from {img.width}x{img.height} "
                    f"to {new_width}x{new_height}"
                )
                
                # Resize image
                resized_img = img.resize(
                    (new_width, new_height),
                    Image.Resampling.LANCZOS
                )
                
                # Determine output path
                if output_path is None:
                    path = Path(image_path)
                    output_path = str(
                        path.parent / f"{path.stem}_resized{path.suffix}"
                    )
                
                # Save resized image
                resized_img.save(output_path, quality=self.quality, optimize=True)
                logger.info(f"Resized image saved to: {output_path}")
                
                return output_path
                
        except Exception as e:
            logger.error(f"Error resizing image: {e}")
            return image_path
    
    def preprocess_image(self, image_path: str) -> Tuple[bool, str]:
        """
        Validate and preprocess an image.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Tuple of (success, processed_image_path)
        """
        # Validate image
        if not self.validate_image(image_path):
            return False, ""
        
        # Resize if needed
        processed_path = self.resize_image(image_path)
        
        return True, processed_path
    
    def convert_to_rgb(self, image_path: str, output_path: Optional[str] = None) -> str:
        """
        Convert image to RGB mode if needed.
        
        Args:
            image_path: Path to the input image
            output_path: Path to save converted image (optional)
            
        Returns:
            Path to the RGB image
        """
        try:
            with Image.open(image_path) as img:
                if img.mode == 'RGB':
                    return image_path
                
                logger.info(f"Converting image from {img.mode} to RGB")
                rgb_img = img.convert('RGB')
                
                if output_path is None:
                    path = Path(image_path)
                    output_path = str(
                        path.parent / f"{path.stem}_rgb.jpg"
                    )
                
                rgb_img.save(output_path, quality=self.quality)
                return output_path
                
        except Exception as e:
            logger.error(f"Error converting to RGB: {e}")
            return image_path
