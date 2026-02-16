"""
Parse and structure responses from Ollama vision models.
"""

import json
import logging
import re
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class ResponseParser:
    """Parse and structure model responses into standardized format."""
    
    def __init__(self, confidence_threshold: float = 0.5):
        """
        Initialize the response parser.
        
        Args:
            confidence_threshold: Minimum confidence score to include objects
        """
        self.confidence_threshold = confidence_threshold
    
    def extract_json_from_text(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Extract JSON object from text that may contain additional content.
        
        Args:
            text: Text potentially containing JSON
            
        Returns:
            Parsed JSON dictionary or None
        """
        try:
            # Try direct JSON parsing first
            return json.loads(text)
        except json.JSONDecodeError:
            # Try to find JSON object in text
            json_pattern = r'\{(?:[^{}]|(?:\{(?:[^{}]|(?:\{[^{}]*\}))*\}))*\}'
            matches = re.findall(json_pattern, text, re.DOTALL)
            
            for match in matches:
                try:
                    return json.loads(match)
                except json.JSONDecodeError:
                    continue
            
            logger.warning("Could not extract JSON from response")
            return None
    
    def convert_percentage_to_pixels(
        self,
        region: Dict[str, float],
        image_width: int,
        image_height: int
    ) -> Dict[str, int]:
        """
        Convert percentage-based coordinates to pixel coordinates.
        
        Args:
            region: Region with percentage coordinates
            image_width: Image width in pixels
            image_height: Image height in pixels
            
        Returns:
            Region with pixel coordinates
        """
        return {
            'x': int(region.get('x_percent', 0) * image_width / 100),
            'y': int(region.get('y_percent', 0) * image_height / 100),
            'width': int(region.get('width_percent', 0) * image_width / 100),
            'height': int(region.get('height_percent', 0) * image_height / 100)
        }
    
    def parse_classification_response(
        self,
        response: Dict[str, Any],
        image_path: str,
        image_width: int,
        image_height: int,
        model: str
    ) -> Dict[str, Any]:
        """
        Parse the model response into standardized classification format.
        
        Args:
            response: Raw response from Ollama
            image_path: Path to the classified image
            image_width: Image width in pixels
            image_height: Image height in pixels
            model: Model name used
            
        Returns:
            Standardized classification result
        """
        try:
            # Extract message content
            message_content = response.get('message', {}).get('content', '')
            
            # Parse JSON from content
            parsed_data = self.extract_json_from_text(message_content)
            
            if not parsed_data:
                # Fallback: create basic response from text
                return self._create_fallback_response(
                    message_content, image_path, model
                )
            
            # Extract objects
            objects = parsed_data.get('objects', [])
            classifications = []
            
            for obj in objects:
                confidence = obj.get('confidence', 0.0)
                
                # Filter by confidence threshold
                if confidence < self.confidence_threshold:
                    continue
                
                # Get region coordinates
                region_percent = obj.get('region', {})
                region_pixels = self.convert_percentage_to_pixels(
                    region_percent, image_width, image_height
                )
                
                classification = {
                    'object': obj.get('name', 'unknown'),
                    'confidence': round(confidence, 3),
                    'region': region_pixels,
                    'description': obj.get('description', '')
                }
                
                classifications.append(classification)
            
            # Build final response
            result = {
                'status': 'success',
                'image_path': image_path,
                'model': model,
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'image_dimensions': {
                    'width': image_width,
                    'height': image_height
                },
                'classifications': classifications,
                'summary': parsed_data.get('summary', 'No summary available'),
                'total_objects': len(classifications)
            }
            
            logger.info(f"Successfully parsed {len(classifications)} classifications")
            return result
            
        except Exception as e:
            logger.error(f"Error parsing classification response: {e}")
            return self._create_error_response(str(e), image_path, model)
    
    def _create_fallback_response(
        self,
        content: str,
        image_path: str,
        model: str
    ) -> Dict[str, Any]:
        """
        Create a fallback response when JSON parsing fails.
        
        Args:
            content: Raw text content
            image_path: Path to the image
            model: Model name
            
        Returns:
            Fallback response dictionary
        """
        return {
            'status': 'partial_success',
            'image_path': image_path,
            'model': model,
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'classifications': [],
            'summary': content[:500],  # Truncate long responses
            'total_objects': 0,
            'note': 'Could not parse structured data, returning raw response'
        }
    
    def _create_error_response(
        self,
        error: str,
        image_path: str,
        model: str
    ) -> Dict[str, Any]:
        """
        Create an error response.
        
        Args:
            error: Error message
            image_path: Path to the image
            model: Model name
            
        Returns:
            Error response dictionary
        """
        return {
            'status': 'error',
            'image_path': image_path,
            'model': model,
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'error': error,
            'classifications': [],
            'total_objects': 0
        }
    
    def format_output(
        self,
        result: Dict[str, Any],
        pretty: bool = True
    ) -> str:
        """
        Format the result as JSON string.
        
        Args:
            result: Result dictionary
            pretty: Whether to pretty-print the JSON
            
        Returns:
            JSON string
        """
        if pretty:
            return json.dumps(result, indent=2, ensure_ascii=False)
        return json.dumps(result, ensure_ascii=False)
