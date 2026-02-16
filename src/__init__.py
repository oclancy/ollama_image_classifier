"""
Image Classifier with Ollama
A Python-based image classification system using Ollama vision models.
"""

__version__ = "1.0.0"
__author__ = "Your Name"

from .image_classifier import ImageClassifier
from .ollama_client import OllamaClient

__all__ = ["ImageClassifier", "OllamaClient"]
