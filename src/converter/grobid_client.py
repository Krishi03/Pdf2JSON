"""
Grobid client wrapper for PDF processing.
"""

import os
import requests
from typing import Optional, Dict, Any
from grobid_client.client import Client as BaseGrobidClient
import logging

logger = logging.getLogger(__name__)


class GrobidClient:
    """Enhanced Grobid client with error handling and configuration."""
    
    def __init__(self, base_url: Optional[str] = None, timeout: Optional[int] = None):
        """Initialize Grobid client.
        
        Args:
            base_url: Grobid server URL
            timeout: Request timeout in seconds
        """
        self.base_url = base_url or os.getenv("GROBID_URL", "http://localhost:8070")
        self.timeout = timeout or int(os.getenv("GROBID_TIMEOUT", "60"))
        
        # Initialize the base Grobid client
        self.client = BaseGrobidClient(self.base_url)
        
        # Test connection
        self._test_connection()
    
    def _test_connection(self) -> bool:
        """Test connection to Grobid server."""
        try:
            response = requests.get(f"{self.base_url}/api/isalive", timeout=10)
            if response.status_code == 200:
                logger.info(f"Successfully connected to Grobid server at {self.base_url}")
                return True
            else:
                logger.warning(f"Grobid server responded with status {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to connect to Grobid server at {self.base_url}: {e}")
            return False
    
    def process_pdf(self, pdf_path: str, process_type: str = "processFulltextDocument") -> Optional[Dict[str, Any]]:
        """Process a PDF file using Grobid.
        
        Args:
            pdf_path: Path to the PDF file
            process_type: Type of processing to perform
            
        Returns:
            Processed document data or None if processing failed
        """
        try:
            logger.info(f"Processing PDF: {pdf_path} with type: {process_type}")
            
            # Read the PDF file
            with open(pdf_path, 'rb') as pdf_file:
                files = {'input': (os.path.basename(pdf_path), pdf_file, 'application/pdf')}
                
                # Prepare parameters
                params = {
                    'generateIDs': '1',
                    'consolidate_header': '1',
                    'consolidate_citations': '1',
                    'include_raw_citations': '1',
                    'include_raw_affiliations': '1',
                    'tei_coordinates': '1'
                }
                
                # Make direct HTTP request to Grobid
                response = requests.post(
                    f"{self.base_url}/api/{process_type}",
                    files=files,
                    params=params,
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    logger.info(f"Successfully processed PDF: {pdf_path}")
                    return response.text
                else:
                    logger.error(f"Grobid API returned status {response.status_code}: {response.text}")
                    return None
                
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {e}")
            return None
    
    def extract_metadata(self, pdf_path: str) -> Optional[Dict[str, Any]]:
        """Extract metadata from PDF.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted metadata or None if extraction failed
        """
        return self.process_pdf(pdf_path, "processHeaderDocument")
    
    def extract_full_text(self, pdf_path: str) -> Optional[Dict[str, Any]]:
        """Extract full text and structure from PDF.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted full text data or None if extraction failed
        """
        return self.process_pdf(pdf_path, "processFulltextDocument")
    
    def is_server_available(self) -> bool:
        """Check if Grobid server is available."""
        return self._test_connection()
