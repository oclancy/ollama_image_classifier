"""
Example usage of the Image Classifier.
"""

from pathlib import Path
import json
from src.image_classifier import ImageClassifier


def example_single_image():
    """Example: Classify a single image."""
    print("=" * 60)
    print("Example 1: Single Image Classification")
    print("=" * 60)
    
    # Initialize classifier
    classifier = ImageClassifier(model='llava')
    
    # Check if dependencies are available
    deps = classifier.check_dependencies()
    print(f"Ollama running: {deps['ollama_running']}")
    print(f"Model available: {deps['model_available']}")
    
    if not deps['model_available']:
        print("Pulling model...")
        classifier.ollama_client.pull_model()
    
    # Classify an image
    image_path = "examples/sample_images/test_image.jpg"
    
    if Path(image_path).exists():
        result = classifier.classify_image(image_path)
        
        # Print results
        print(f"\nStatus: {result['status']}")
        print(f"Total objects: {result['total_objects']}")
        print(f"\nSummary: {result['summary']}")
        
        print("\nDetected objects:")
        for obj in result['classifications']:
            print(f"  - {obj['object']}: {obj['confidence']:.2%}")
            print(f"    Region: {obj['region']}")
            print(f"    Description: {obj['description']}")
        
        # Save to file
        with open('output_single.json', 'w') as f:
            json.dump(result, f, indent=2)
        print("\nResults saved to output_single.json")
    else:
        print(f"Image not found: {image_path}")
        print("Please add a test image to examples/sample_images/")


def example_batch_processing():
    """Example: Batch process multiple images."""
    print("\n" + "=" * 60)
    print("Example 2: Batch Image Classification")
    print("=" * 60)
    
    # Initialize classifier
    classifier = ImageClassifier(model='llava')
    
    # Get all images from directory
    image_dir = Path("examples/sample_images")
    
    if image_dir.exists():
        image_paths = [
            str(p) for p in image_dir.glob("*.jpg")
        ]
        
        if image_paths:
            print(f"Processing {len(image_paths)} images...")
            
            # Classify batch
            results = classifier.classify_batch(image_paths)
            
            # Print summary
            successful = sum(1 for r in results if r['status'] == 'success')
            print(f"\nProcessed {successful}/{len(results)} images successfully")
            
            # Save results
            batch_result = {
                'total_images': len(results),
                'successful': successful,
                'results': results
            }
            
            with open('output_batch.json', 'w') as f:
                json.dump(batch_result, f, indent=2)
            print("Results saved to output_batch.json")
        else:
            print("No images found in examples/sample_images/")
    else:
        print("Directory not found: examples/sample_images/")


def example_custom_config():
    """Example: Use custom configuration."""
    print("\n" + "=" * 60)
    print("Example 3: Custom Configuration")
    print("=" * 60)
    
    # Initialize with custom settings
    classifier = ImageClassifier(
        model='llava:13b',  # Use specific model version
        host='http://localhost:11434'
    )
    
    # Modify confidence threshold
    classifier.response_parser.confidence_threshold = 0.7
    
    print(f"Using model: {classifier.ollama_client.model}")
    print(f"Confidence threshold: {classifier.response_parser.confidence_threshold}")
    
    # Classify with custom settings
    image_path = "examples/sample_images/test_image.jpg"
    
    if Path(image_path).exists():
        result = classifier.classify_image(image_path)
        print(f"\nFound {result['total_objects']} high-confidence objects")


def example_formatted_output():
    """Example: Get formatted JSON output."""
    print("\n" + "=" * 60)
    print("Example 4: Formatted Output")
    print("=" * 60)
    
    classifier = ImageClassifier()
    
    image_path = "examples/sample_images/test_image.jpg"
    
    if Path(image_path).exists():
        result = classifier.classify_image(image_path)
        
        # Get pretty-printed JSON
        json_output = classifier.get_formatted_output(result, pretty=True)
        print("\nPretty JSON:")
        print(json_output)
        
        # Get compact JSON
        json_compact = classifier.get_formatted_output(result, pretty=False)
        print(f"\nCompact JSON length: {len(json_compact)} characters")


if __name__ == "__main__":
    # Run examples
    try:
        example_single_image()
        # example_batch_processing()
        # example_custom_config()
        # example_formatted_output()
    except Exception as e:
        print(f"Error: {e}")
        print("\nMake sure:")
        print("1. Ollama is running (ollama serve)")
        print("2. A vision model is installed (ollama pull llava)")
        print("3. Sample images are in examples/sample_images/")
