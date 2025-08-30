"""
JSON formatter for converting extracted content to JSON format.
"""

import json
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class JSONFormatter:
    """Formatter for converting extracted content to JSON."""
    
    def __init__(self, pretty_print: bool = True):
        """Initialize JSON formatter.
        
        Args:
            pretty_print: Whether to format JSON with indentation
        """
        self.pretty_print = pretty_print
    
    def format_document(self, document_data: Dict[str, Any]) -> str:
        """Format document data to JSON string.
        
        Args:
            document_data: Structured document data
            
        Returns:
            JSON string representation
        """
        try:
            if self.pretty_print:
                return json.dumps(document_data, indent=2, ensure_ascii=False)
            else:
                return json.dumps(document_data, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error formatting document to JSON: {e}")
            return "{}"
    
    def format_metadata(self, metadata: Dict[str, Any]) -> str:
        """Format metadata to JSON string.
        
        Args:
            metadata: Document metadata
            
        Returns:
            JSON string representation of metadata
        """
        try:
            if self.pretty_print:
                return json.dumps(metadata, indent=2, ensure_ascii=False)
            else:
                return json.dumps(metadata, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error formatting metadata to JSON: {e}")
            return "{}"
    
    def format_sections(self, sections: List[Dict[str, Any]]) -> str:
        """Format sections to JSON string.
        
        Args:
            sections: Document sections
            
        Returns:
            JSON string representation of sections
        """
        try:
            if self.pretty_print:
                return json.dumps(sections, indent=2, ensure_ascii=False)
            else:
                return json.dumps(sections, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error formatting sections to JSON: {e}")
            return "[]"
    
    def format_tables(self, tables: List[Dict[str, Any]]) -> str:
        """Format tables to JSON string.
        
        Args:
            tables: Document tables
            
        Returns:
            JSON string representation of tables
        """
        try:
            if self.pretty_print:
                return json.dumps(tables, indent=2, ensure_ascii=False)
            else:
                return json.dumps(tables, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error formatting tables to JSON: {e}")
            return "[]"
    
    def format_references(self, references: List[Dict[str, Any]]) -> str:
        """Format references to JSON string.
        
        Args:
            references: Document references
            
        Returns:
            JSON string representation of references
        """
        try:
            if self.pretty_print:
                return json.dumps(references, indent=2, ensure_ascii=False)
            else:
                return json.dumps(references, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error formatting references to JSON: {e}")
            return "[]"
    
    def save_to_file(self, document_data: Dict[str, Any], file_path: str) -> bool:
        """Save formatted JSON to file.
        
        Args:
            document_data: Document data to save
            file_path: Path to output file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                if self.pretty_print:
                    json.dump(document_data, f, indent=2, ensure_ascii=False)
                else:
                    json.dump(document_data, f, ensure_ascii=False)
            logger.info(f"Successfully saved JSON to {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving JSON to {file_path}: {e}")
            return False
