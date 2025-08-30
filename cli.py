#!/usr/bin/env python3
"""
Command-line interface for PDF to JSON/Markdown converter.
"""

import os
import sys
import click
import logging
from pathlib import Path
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from converter import PDFConverter

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """PDF to JSON/Markdown Converter using Grobid."""
    pass


@cli.command()
@click.argument('pdf_path', type=click.Path(exists=True, file_okay=True, dir_okay=False))
@click.option('--output-format', '-f', 
              type=click.Choice(['json', 'markdown']), 
              default='json',
              help='Output format (default: json)')
@click.option('--output-path', '-o', 
              type=click.Path(file_okay=True, dir_okay=False),
              help='Output file path (optional)')
@click.option('--grobid-url', 
              envvar='GROBID_URL',
              default='http://localhost:8070',
              help='Grobid server URL')
@click.option('--grobid-timeout', 
              envvar='GROBID_TIMEOUT',
              default=60,
              type=int,
              help='Grobid request timeout in seconds')
@click.option('--verbose', '-v', 
              is_flag=True,
              help='Enable verbose logging')
def convert(pdf_path, output_format, output_path, grobid_url, grobid_timeout, verbose):
    """Convert PDF to JSON or Markdown format."""
    
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Initialize converter
        click.echo(f"Initializing PDF converter...")
        converter = PDFConverter(grobid_url, grobid_timeout)
        
        # Check Grobid server status
        status = converter.get_conversion_status()
        if not status['grobid_server_available']:
            click.echo(f"⚠️  Warning: Grobid server at {grobid_url} is not available")
            if not click.confirm("Continue anyway?"):
                return
        
        # Convert PDF
        click.echo(f"Converting {pdf_path} to {output_format.upper()}...")
        
        if output_format == 'json':
            result = converter.convert_to_json(pdf_path, output_path)
        else:
            result = converter.convert_to_markdown(pdf_path, output_path)
        
        if result:
            click.echo(f"✅ Successfully converted PDF to {output_format.upper()}")
            
            if output_path:
                click.echo(f"Output saved to: {output_path}")
            else:
                # Display first 500 characters of result
                preview = result[:500]
                if len(result) > 500:
                    preview += "..."
                click.echo(f"Preview:\n{preview}")
        else:
            click.echo(f"❌ Failed to convert PDF")
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"❌ Error: {e}")
        if verbose:
            logger.exception("Conversion failed")
        sys.exit(1)


@cli.command()
@click.option('--grobid-url', 
              envvar='GROBID_URL',
              default='http://localhost:8070',
              help='Grobid server URL')
def status(grobid_url):
    """Check conversion system status."""
    
    try:
        converter = PDFConverter(grobid_url)
        status_info = converter.get_conversion_status()
        
        click.echo("📊 Conversion System Status")
        click.echo("=" * 40)
        click.echo(f"Grobid Server: {'🟢 Available' if status_info['grobid_server_available'] else '🔴 Unavailable'}")
        click.echo(f"Grobid URL: {status_info['grobid_url']}")
        click.echo(f"Supported Formats: {', '.join(status_info['supported_formats'])}")
        click.echo(f"Max File Size: {status_info['max_file_size_mb']} MB")
        
        if not status_info['grobid_server_available']:
            click.echo("\n⚠️  Grobid server is not available. Please ensure it's running.")
            click.echo(f"   Expected URL: {grobid_url}")
        
    except Exception as e:
        click.echo(f"❌ Error checking status: {e}")
        sys.exit(1)


@cli.command()
@click.argument('pdf_path', type=click.Path(exists=True, file_okay=True, dir_okay=False))
@click.option('--grobid-url', 
              envvar='GROBID_URL',
              default='http://localhost:8070',
              help='Grobid server URL')
def info(pdf_path, grobid_url):
    """Extract basic information from PDF without full conversion."""
    
    try:
        converter = PDFConverter(grobid_url)
        
        # Check if Grobid server is available
        if not converter.grobid_client.is_server_available():
            click.echo(f"❌ Grobid server at {grobid_url} is not available")
            sys.exit(1)
        
        click.echo(f"📄 Extracting information from: {pdf_path}")
        
        # Extract metadata only
        tei_data = converter.grobid_client.extract_metadata(pdf_path)
        if tei_data:
            from parsers.tei_parser import TEIParser
            parser = TEIParser(tei_data)
            metadata = parser.extract_metadata()
            
            click.echo("\n📋 Document Information")
            click.echo("=" * 30)
            
            if metadata.get('title'):
                click.echo(f"Title: {metadata['title']}")
            
            if metadata.get('authors'):
                click.echo(f"Authors: {', '.join(metadata['authors'])}")
            
            if metadata.get('abstract'):
                abstract = metadata['abstract'][:200]
                if len(metadata['abstract']) > 200:
                    abstract += "..."
                click.echo(f"Abstract: {abstract}")
            
            if metadata.get('keywords'):
                click.echo(f"Keywords: {', '.join(metadata['keywords'])}")
            
            if metadata.get('publisher'):
                click.echo(f"Publisher: {metadata['publisher']}")
            
            if metadata.get('publication_date'):
                click.echo(f"Publication Date: {metadata['publication_date']}")
                
        else:
            click.echo("❌ Failed to extract document information")
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"❌ Error: {e}")
        sys.exit(1)


@cli.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option('--output-format', '-f', 
              type=click.Choice(['json', 'markdown']), 
              default='json',
              help='Output format (default: json)')
@click.option('--output-dir', '-o', 
              type=click.Path(file_okay=False, dir_okay=True),
              help='Output directory (default: same as input)')
@click.option('--grobid-url', 
              envvar='GROBID_URL',
              default='http://localhost:8070',
              help='Grobid server URL')
@click.option('--recursive', '-r',
              is_flag=True,
              help='Process subdirectories recursively')
def batch(directory, output_format, output_dir, grobid_url, recursive):
    """Convert multiple PDFs in a directory."""
    
    try:
        # Initialize converter
        converter = PDFConverter(grobid_url)
        
        # Check Grobid server status
        if not converter.grobid_client.is_server_available():
            click.echo(f"❌ Grobid server at {grobid_url} is not available")
            sys.exit(1)
        
        # Find PDF files
        pdf_files = []
        if recursive:
            pdf_files = list(Path(directory).rglob("*.pdf"))
        else:
            pdf_files = list(Path(directory).glob("*.pdf"))
        
        if not pdf_files:
            click.echo(f"No PDF files found in {directory}")
            return
        
        click.echo(f"Found {len(pdf_files)} PDF files")
        
        # Set output directory
        if not output_dir:
            output_dir = directory
        
        # Process each PDF
        successful = 0
        failed = 0
        
        for pdf_file in pdf_files:
            try:
                click.echo(f"Processing: {pdf_file.name}")
                
                # Generate output path
                output_filename = pdf_file.stem + f".{output_format}"
                output_path = Path(output_dir) / output_filename
                
                # Convert
                if output_format == 'json':
                    result = converter.convert_to_json(str(pdf_file), str(output_path))
                else:
                    result = converter.convert_to_markdown(str(pdf_file), str(output_path))
                
                if result:
                    successful += 1
                    click.echo(f"  ✅ Success: {output_filename}")
                else:
                    failed += 1
                    click.echo(f"  ❌ Failed: {pdf_file.name}")
                    
            except Exception as e:
                failed += 1
                click.echo(f"  ❌ Error processing {pdf_file.name}: {e}")
        
        # Summary
        click.echo(f"\n📊 Batch Processing Complete")
        click.echo(f"Successful: {successful}")
        click.echo(f"Failed: {failed}")
        click.echo(f"Total: {len(pdf_files)}")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    cli()
