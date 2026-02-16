"""
Unit tests for the Image Classifier.
"""

import pytest
from pathlib import Path
import tempfile
from PIL import Image

from src.image_classifier import ImageClassifier
from src.image_processor import ImageProcessor
from src.response_parser import ResponseParser


class TestImageProcessor:
    """Test cases for ImageProcessor."""
    
    def test_validate_image_valid(self, tmp_path):
        """Test validation of valid image."""
        # Create a test image
        img_path = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='red')
        img.save(img_path)
        
        processor = ImageProcessor()
        assert processor.validate_image(str(img_path)) is True
    
    def test_validate_image_invalid_format(self, tmp_path):
        """Test validation of invalid format."""
        # Create a non-image file
        file_path = tmp_path / "test.txt"
        file_path.write_text("not an image")
        
        processor = ImageProcessor()
        assert processor.validate_image(str(file_path)) is False
    
    def test_get_image_info(self, tmp_path):
        """Test getting image information."""
        img_path = tmp_path / "test.jpg"
        img = Image.new('RGB', (200, 150), color='blue')
        img.save(img_path)
        
        processor = ImageProcessor()
        info = processor.get_image_info(str(img_path))
        
        assert info['width'] == 200
        assert info['height'] == 150
        assert info['format'] == 'JPEG'
    
    def test_resize_image(self, tmp_path):
        """Test image resizing."""
        img_path = tmp_path / "test.jpg"
        img = Image.new('RGB', (3000, 2000), color='green')
        img.save(img_path)
        
        processor = ImageProcessor(max_size=1000)
        resized_path = processor.resize_image(str(img_path))
        
        with Image.open(resized_path) as resized_img:
            assert max(resized_img.width, resized_img.height) <= 1000


class TestResponseParser:
    """Test cases for ResponseParser."""
    
    def test_extract_json_from_text(self):
        """Test JSON extraction from text."""
        parser = ResponseParser()
        
        text = 'Here is the result: {"key": "value"} and more text'
        result = parser.extract_json_from_text(text)
        
        assert result == {"key": "value"}
    
    def test_convert_percentage_to_pixels(self):
        """Test coordinate conversion."""
        parser = ResponseParser()
        
        region = {
            'x_percent': 50,
            'y_percent': 25,
            'width_percent': 20,
            'height_percent': 30
        }
        
        result = parser.convert_percentage_to_pixels(region, 1000, 800)
        
        assert result['x'] == 500
        assert result['y'] == 200
        assert result['width'] == 200
        assert result['height'] == 240
    
    def test_format_output(self):
        """Test output formatting."""
        parser = ResponseParser()
        
        data = {"key": "value", "number": 42}
        
        # Pretty format
        pretty = parser.format_output(data, pretty=True)
        assert '\n' in pretty
        
        # Compact format
        compact = parser.format_output(data, pretty=False)
        assert '\n' not in compact


class TestImageClassifier:
    """Test cases for ImageClassifier."""
    
    def test_initialization(self):
        """Test classifier initialization."""
        classifier = ImageClassifier()
        
        assert classifier.ollama_client is not None
        assert classifier.image_processor is not None
        assert classifier.response_parser is not None
    
    def test_load_default_config(self):
        """Test loading default configuration."""
        classifier = ImageClassifier()
        config = classifier._get_default_config()
        
        assert 'ollama' in config
        assert 'image' in config
        assert 'classification' in config
    
    @pytest.mark.skipif(
        not Path("config.yaml").exists(),
        reason="Config file not found"
    )
    def test_load_config_file(self):
        """Test loading configuration from file."""
        classifier = ImageClassifier(config_path="config.yaml")
        
        assert classifier.config is not None
        assert 'ollama' in classifier.config


# Integration tests (require Ollama to be running)
class TestIntegration:
    """Integration tests requiring Ollama."""
    
    @pytest.mark.integration
    def test_check_dependencies(self):
        """Test dependency checking."""
        classifier = ImageClassifier()
        deps = classifier.check_dependencies()
        
        assert 'ollama_running' in deps
        assert 'model_available' in deps
    
    @pytest.mark.integration
    def test_classify_image(self, tmp_path):
        """Test image classification (requires Ollama)."""
        # Create a test image
        img_path = tmp_path / "test.jpg"
        img = Image.new('RGB', (500, 500), color='red')
        img.save(img_path)
        
        classifier = ImageClassifier()
        result = classifier.classify_image(str(img_path))
        
        assert 'status' in result
        assert 'classifications' in result
        assert 'total_objects' in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
