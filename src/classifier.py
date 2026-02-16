"""
Command-line interface for image classification.
"""

import click
import json
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.progress import Progress
from rich import print as rprint

from .image_classifier import ImageClassifier

console = Console()


@click.group()
def cli():
    """Image Classifier using Ollama vision models."""
    pass


@cli.command()
@click.option(
    '--image', '-i',
    required=True,
    type=click.Path(exists=True),
    help='Path to the image file'
)
@click.option(
    '--model', '-m',
    default='llava',
    help='Ollama model to use (default: llava)'
)
@click.option(
    '--output', '-o',
    type=click.Path(),
    help='Output file path for JSON results'
)
@click.option(
    '--pretty/--no-pretty',
    default=True,
    help='Pretty print JSON output'
)
@click.option(
    '--config', '-c',
    type=click.Path(exists=True),
    help='Path to configuration file'
)
def classify(image, model, output, pretty, config):
    """Classify objects in a single image."""
    try:
        console.print(f"[bold blue]Initializing classifier with model: {model}[/bold blue]")
        
        # Initialize classifier
        classifier = ImageClassifier(config_path=config, model=model)
        
        # Check dependencies
        console.print("[yellow]Checking dependencies...[/yellow]")
        deps = classifier.check_dependencies()
        
        if not deps['ollama_running']:
            console.print("[bold red]Error: Ollama is not running![/bold red]")
            console.print("Please start Ollama and try again.")
            sys.exit(1)
        
        if not deps['model_available']:
            console.print(f"[yellow]Model '{model}' not found. Attempting to pull...[/yellow]")
            if not classifier.ollama_client.pull_model():
                console.print("[bold red]Failed to pull model![/bold red]")
                sys.exit(1)
        
        # Classify image
        console.print(f"[bold green]Classifying image: {image}[/bold green]")
        
        with Progress() as progress:
            task = progress.add_task("[cyan]Processing...", total=100)
            result = classifier.classify_image(image)
            progress.update(task, completed=100)
        
        # Display results
        if result['status'] == 'success':
            console.print(f"\n[bold green]✓ Classification successful![/bold green]")
            console.print(f"Found {result['total_objects']} objects\n")
            
            # Create table
            table = Table(title="Detected Objects")
            table.add_column("Object", style="cyan")
            table.add_column("Confidence", style="magenta")
            table.add_column("Region (x, y, w, h)", style="green")
            table.add_column("Description", style="yellow")
            
            for obj in result['classifications']:
                region = obj['region']
                table.add_row(
                    obj['object'],
                    f"{obj['confidence']:.2%}",
                    f"({region['x']}, {region['y']}, {region['width']}, {region['height']})",
                    obj['description'][:50] + "..." if len(obj['description']) > 50 else obj['description']
                )
            
            console.print(table)
            console.print(f"\n[italic]{result['summary']}[/italic]\n")
        else:
            console.print(f"[bold red]✗ Classification failed![/bold red]")
            console.print(f"Error: {result.get('error', 'Unknown error')}")
        
        # Save or print JSON
        json_output = classifier.get_formatted_output(result, pretty)
        
        if output:
            with open(output, 'w') as f:
                f.write(json_output)
            console.print(f"[green]Results saved to: {output}[/green]")
        else:
            console.print("\n[bold]JSON Output:[/bold]")
            rprint(json.loads(json_output))
        
    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
        sys.exit(1)


@cli.command()
@click.option(
    '--directory', '-d',
    required=True,
    type=click.Path(exists=True),
    help='Directory containing images'
)
@click.option(
    '--model', '-m',
    default='llava',
    help='Ollama model to use (default: llava)'
)
@click.option(
    '--output', '-o',
    type=click.Path(),
    help='Output file path for JSON results'
)
@click.option(
    '--pattern', '-p',
    default='*.jpg',
    help='File pattern to match (default: *.jpg)'
)
def batch(directory, model, output, pattern):
    """Classify objects in multiple images from a directory."""
    try:
        # Find images
        image_paths = list(Path(directory).glob(pattern))
        
        if not image_paths:
            console.print(f"[yellow]No images found matching pattern: {pattern}[/yellow]")
            return
        
        console.print(f"[bold blue]Found {len(image_paths)} images[/bold blue]")
        
        # Initialize classifier
        classifier = ImageClassifier(model=model)
        
        # Process batch
        results = []
        
        with Progress() as progress:
            task = progress.add_task("[cyan]Processing images...", total=len(image_paths))
            
            for img_path in image_paths:
                result = classifier.classify_image(str(img_path))
                results.append(result)
                progress.update(task, advance=1)
        
        # Summary
        successful = sum(1 for r in results if r['status'] == 'success')
        console.print(f"\n[bold green]Processed {successful}/{len(results)} images successfully[/bold green]")
        
        # Save results
        batch_result = {
            'total_images': len(results),
            'successful': successful,
            'results': results
        }
        
        json_output = json.dumps(batch_result, indent=2)
        
        if output:
            with open(output, 'w') as f:
                f.write(json_output)
            console.print(f"[green]Results saved to: {output}[/green]")
        else:
            rprint(batch_result)
        
    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
        sys.exit(1)


@cli.command()
@click.option(
    '--model', '-m',
    default='llava',
    help='Model to check/pull'
)
def setup(model):
    """Setup and verify the classifier environment."""
    try:
        console.print("[bold blue]Setting up Image Classifier...[/bold blue]\n")
        
        # Initialize classifier
        classifier = ImageClassifier(model=model)
        
        # Check dependencies
        console.print("[yellow]Checking dependencies...[/yellow]")
        deps = classifier.check_dependencies()
        
        # Display status
        table = Table(title="Dependency Status")
        table.add_column("Component", style="cyan")
        table.add_column("Status", style="magenta")
        
        table.add_row(
            "Ollama Server",
            "[green]✓ Running[/green]" if deps['ollama_running'] else "[red]✗ Not running[/red]"
        )
        table.add_row(
            f"Model ({model})",
            "[green]✓ Available[/green]" if deps['model_available'] else "[yellow]⚠ Not found[/yellow]"
        )
        
        console.print(table)
        
        # Pull model if needed
        if deps['ollama_running'] and not deps['model_available']:
            console.print(f"\n[yellow]Pulling model: {model}[/yellow]")
            if classifier.ollama_client.pull_model():
                console.print("[green]✓ Model pulled successfully![/green]")
            else:
                console.print("[red]✗ Failed to pull model[/red]")
        
        console.print("\n[bold green]Setup complete![/bold green]")
        
    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
        sys.exit(1)


if __name__ == '__main__':
    cli()
