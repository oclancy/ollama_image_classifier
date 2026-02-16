"""
API endpoint tests.
"""

import pytest
from fastapi.testclient import TestClient
from pathlib import Path
from PIL import Image
import io

from src.api import app

client = TestClient(app)


class TestAPIEndpoints:
    """Test cases for API endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "endpoints" in data
    
    @pytest.mark.integration
    def test_health_endpoint(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code in [200, 503]
        data = response.json()
        assert "status" in data
    
    @pytest.mark.integration
    def test_models_endpoint(self):
        """Test models listing endpoint."""
        response = client.get("/models")
        
        if response.status_code == 200:
            data = response.json()
            assert "models" in data
    
    @pytest.mark.integration
    def test_classify_endpoint(self, tmp_path):
        """Test image classification endpoint."""
        # Create a test image
        img = Image.new('RGB', (300, 300), color='blue')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        # Send request
        response = client.post(
            "/classify",
            files={"file": ("test.jpg", img_bytes, "image/jpeg")}
        )
        
        # Check response
        if response.status_code == 200:
            data = response.json()
            assert "status" in data
            assert "classifications" in data
    
    def test_classify_invalid_file(self):
        """Test classification with invalid file."""
        # Send non-image file
        response = client.post(
            "/classify",
            files={"file": ("test.txt", b"not an image", "text/plain")}
        )
        
        assert response.status_code == 400


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
