"""
Main PDF converter class for orchestrating the conversion process.
"""

import os
import logging
from typing import Dict, Any, Optional, Union
from pathlib import Path

from .grobid_client import GrobidClient
from src.parsers.tei_parser import TEIParser
from src.formatters.json_formatter import JSONFormatter
from src.formatters.markdown_formatter import MarkdownFormatter

logger = logging.getLogger(__name__)


class PDFConverter:
    """Main PDF converter class that orchestrates the conversion process."""
    
    def __init__(self, grobid_url: Optional[str] = None, grobid_timeout: Optional[int] = None):
        """Initialize PDF converter.
        
        Args:
            grobid_url: Grobid server URL
            grobid_timeout: Request timeout in seconds
        """
        self.grobid_client = GrobidClient(grobid_url, grobid_timeout)
        self.json_formatter = JSONFormatter()
        self.markdown_formatter = MarkdownFormatter()
        
        # Check if Grobid server is available
        if not self.grobid_client.is_server_available():
            logger.warning("Grobid server is not available. Conversion may fail.")
    
    def convert_to_json(self, pdf_path: str, output_path: Optional[str] = None) -> Optional[str]:
        """Convert PDF to JSON format.
        
        Args:
            pdf_path: Path to input PDF file
            output_path: Path for output JSON file (optional)
            
        Returns:
            JSON string if successful, None otherwise
        """
        try:
            logger.info(f"Converting PDF to JSON: {pdf_path}")
            
            # Extract content from PDF
            document_data = self._extract_document_data(pdf_path)
            if not document_data:
                logger.error(f"Failed to extract data from PDF: {pdf_path}")
                return None
            
            # Format to JSON
            json_content = self.json_formatter.format_document(document_data)
            
            # Save to file if output path provided
            if output_path:
                if self.json_formatter.save_to_file(document_data, output_path):
                    logger.info(f"Successfully saved JSON to: {output_path}")
                else:
                    logger.error(f"Failed to save JSON to: {output_path}")
            
            return json_content
            
        except Exception as e:
            logger.error(f"Error converting PDF to JSON: {e}")
            return None
    
    def convert_to_markdown(self, pdf_path: str, output_path: Optional[str] = None) -> Optional[str]:
        """Convert PDF to Markdown format.
        
        Args:
            pdf_path: Path to input PDF file
            output_path: Path for output Markdown file (optional)
            
        Returns:
            Markdown string if successful, None otherwise
        """
        try:
            logger.info(f"Converting PDF to Markdown: {pdf_path}")
            
            # Extract content from PDF
            document_data = self._extract_document_data(pdf_path)
            if not document_data:
                logger.error(f"Failed to extract data from PDF: {pdf_path}")
                return None
            
            # Format to Markdown
            markdown_content = self.markdown_formatter.format_document(document_data)
            
            # Save to file if output path provided
            if output_path:
                if self.markdown_formatter.save_to_file(document_data, output_path):
                    logger.info(f"Successfully saved Markdown to: {output_path}")
                else:
                    logger.error(f"Failed to save Markdown to: {output_path}")
            
            return markdown_content
            
        except Exception as e:
            logger.error(f"Error converting PDF to Markdown: {e}")
            return None
    
    def convert(self, pdf_path: str, output_format: str = "json", output_path: Optional[str] = None) -> Optional[str]:
        """Convert PDF to specified format.
        
        Args:
            pdf_path: Path to input PDF file
            output_format: Output format ("json" or "markdown")
            output_path: Path for output file (optional)
            
        Returns:
            Converted content string if successful, None otherwise
        """
        if output_format.lower() == "json":
            return self.convert_to_json(pdf_path, output_path)
        elif output_format.lower() == "markdown":
            return self.convert_to_markdown(pdf_path, output_path)
        else:
            logger.error(f"Unsupported output format: {output_format}")
            return None
    
    def _extract_document_data(self, pdf_path: str) -> Optional[Dict[str, Any]]:
        """Extract structured data from PDF.
        
        Args:
            pdf_path: Path to input PDF file
            
        Returns:
            Structured document data or None if extraction failed
        """
        try:
            # Validate input file
            if not self._validate_pdf_file(pdf_path):
                return None
            
            # Extract full text and structure
            tei_data = self.grobid_client.extract_full_text(pdf_path)
            if not tei_data:
                logger.error(f"Failed to extract TEI data from PDF: {pdf_path}")
                return None
            
            # Parse TEI XML content
            tei_parser = TEIParser(tei_data)
            
            # Extract all components
            metadata = tei_parser.extract_metadata()
            sections = tei_parser.extract_sections()
            tables = tei_parser.extract_tables()
            references = tei_parser.extract_references()
            
            # Build document structure
            document_data = {
                "metadata": metadata,
                "content": {
                    "sections": sections,
                    "tables": tables,
                    "references": references
                }
            }
            
            logger.info(f"Successfully extracted data from PDF: {pdf_path}")
            return document_data
            
        except Exception as e:
            logger.error(f"Error extracting document data: {e}")
            return None
    
    def _validate_pdf_file(self, pdf_path: str) -> bool:
        """Validate PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check if file exists
            if not os.path.exists(pdf_path):
                logger.error(f"PDF file does not exist: {pdf_path}")
                return False
            
            # Check file extension
            if not pdf_path.lower().endswith('.pdf'):
                logger.error(f"File is not a PDF: {pdf_path}")
                return False
            
            # Check file size
            file_size = os.path.getsize(pdf_path)
            max_size = int(os.getenv("MAX_FILE_SIZE", "50")) * 1024 * 1024  # Convert MB to bytes
            
            if file_size > max_size:
                logger.error(f"PDF file too large: {file_size} bytes (max: {max_size} bytes)")
                return False
            
            logger.info(f"PDF file validation passed: {pdf_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error validating PDF file: {e}")
            return False
    
    def get_supported_formats(self) -> list:
        """Get list of supported output formats.
        
        Returns:
            List of supported formats
        """
        return ["json", "markdown"]
    
    def get_conversion_status(self) -> Dict[str, Any]:
        """Get conversion system status.
        
        Returns:
            Status information dictionary
        """
        return {
            "grobid_server_available": self.grobid_client.is_server_available(),
            "grobid_url": self.grobid_client.base_url,
            "supported_formats": self.get_supported_formats(),
            "max_file_size_mb": int(os.getenv("MAX_FILE_SIZE", "50"))
        }
