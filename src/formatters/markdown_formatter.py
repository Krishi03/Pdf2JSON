"""
Markdown formatter for converting extracted content to Markdown format.
"""

from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class MarkdownFormatter:
    """Formatter for converting extracted content to Markdown."""
    
    def __init__(self, include_metadata: bool = True, include_tables: bool = True, include_references: bool = True):
        """Initialize Markdown formatter.
        
        Args:
            include_metadata: Whether to include document metadata
            include_tables: Whether to include tables
            include_references: Whether to include references
        """
        self.include_metadata = include_metadata
        self.include_tables = include_tables
        self.include_references = include_references
    
    def format_document(self, document_data: Dict[str, Any]) -> str:
        """Format document data to Markdown string.
        
        Args:
            document_data: Structured document data
            
        Returns:
            Markdown string representation
        """
        try:
            markdown_parts = []
            
            # Add metadata section
            if self.include_metadata and 'metadata' in document_data:
                markdown_parts.append(self._format_metadata(document_data['metadata']))
                markdown_parts.append("")  # Empty line for separation
            
            # Add content sections
            if 'content' in document_data:
                content = document_data['content']
                
                # Add sections
                if 'sections' in content:
                    markdown_parts.append(self._format_sections(content['sections']))
                
                # Add tables
                if self.include_tables and 'tables' in content:
                    markdown_parts.append(self._format_tables(content['tables']))
                
                # Add references
                if self.include_references and 'references' in content:
                    markdown_parts.append(self._format_references(content['references']))
            
            return "\n".join(markdown_parts)
            
        except Exception as e:
            logger.error(f"Error formatting document to Markdown: {e}")
            return "# Error formatting document"
    
    def _format_metadata(self, metadata: Dict[str, Any]) -> str:
        """Format metadata to Markdown.
        
        Args:
            metadata: Document metadata
            
        Returns:
            Markdown string representation of metadata
        """
        metadata_parts = []
        
        # Title
        if 'title' in metadata and metadata['title']:
            metadata_parts.append(f"# {metadata['title']}")
            metadata_parts.append("")
        
        # Authors
        if 'authors' in metadata and metadata['authors']:
            authors_text = ", ".join(metadata['authors'])
            metadata_parts.append(f"**Authors:** {authors_text}")
            metadata_parts.append("")
        
        # Abstract
        if 'abstract' in metadata and metadata['abstract']:
            metadata_parts.append("## Abstract")
            metadata_parts.append(metadata['abstract'])
            metadata_parts.append("")
        
        # Keywords
        if 'keywords' in metadata and metadata['keywords']:
            keywords_text = ", ".join(metadata['keywords'])
            metadata_parts.append(f"**Keywords:** {keywords_text}")
            metadata_parts.append("")
        
        # Publication info
        if 'publisher' in metadata and metadata['publisher']:
            metadata_parts.append(f"**Publisher:** {metadata['publisher']}")
        
        if 'publication_date' in metadata and metadata['publication_date']:
            metadata_parts.append(f"**Publication Date:** {metadata['publication_date']}")
        
        return "\n".join(metadata_parts)
    
    def _format_sections(self, sections: List[Dict[str, Any]], level: int = 0) -> str:
        """Format sections to Markdown.
        
        Args:
            sections: Document sections
            level: Current heading level
            
        Returns:
            Markdown string representation of sections
        """
        if not sections:
            return ""
        
        section_parts = []
        
        for section in sections:
            # Section title
            if section.get('title'):
                heading_level = min(level + section.get('level', 1), 6)  # Max h6
                heading_marker = "#" * heading_level
                section_parts.append(f"{heading_marker} {section['title']}")
                section_parts.append("")
            
            # Section content
            if section.get('content'):
                section_parts.append(section['content'])
                section_parts.append("")
            
            # Subsections
            if section.get('subsections'):
                subsection_content = self._format_sections(section['subsections'], level + 1)
                if subsection_content:
                    section_parts.append(subsection_content)
                    section_parts.append("")
        
        return "\n".join(section_parts)
    
    def _format_tables(self, tables: List[Dict[str, Any]]) -> str:
        """Format tables to Markdown.
        
        Args:
            tables: Document tables
            
        Returns:
            Markdown string representation of tables
        """
        if not tables:
            return ""
        
        table_parts = []
        
        for i, table in enumerate(tables):
            # Table caption
            if table.get('caption'):
                table_parts.append(f"**Table {i+1}:** {table['caption']}")
                table_parts.append("")
            
            # Table content
            if table.get('rows'):
                rows = table['rows']
                if rows:
                    # Header row
                    header_row = "| " + " | ".join(rows[0]) + " |"
                    table_parts.append(header_row)
                    
                    # Separator row
                    separator = "| " + " | ".join(["---"] * len(rows[0])) + " |"
                    table_parts.append(separator)
                    
                    # Data rows
                    for row in rows[1:]:
                        data_row = "| " + " | ".join(row) + " |"
                        table_parts.append(data_row)
                    
                    table_parts.append("")
        
        return "\n".join(table_parts)
    
    def _format_references(self, references: List[Dict[str, Any]]) -> str:
        """Format references to Markdown.
        
        Args:
            references: Document references
            
        Returns:
            Markdown string representation of references
        """
        if not references:
            return ""
        
        reference_parts = []
        reference_parts.append("## References")
        reference_parts.append("")
        
        for i, ref in enumerate(references, 1):
            ref_parts = []
            
            # Authors
            if ref.get('authors'):
                authors_text = ", ".join(ref['authors'])
                ref_parts.append(f"{i}. **{authors_text}**")
            else:
                ref_parts.append(f"{i}.")
            
            # Title
            if ref.get('title'):
                ref_parts.append(f"   {ref['title']}")
            
            # Publication info
            pub_info = []
            if ref.get('publisher'):
                pub_info.append(ref['publisher'])
            if ref.get('year'):
                pub_info.append(ref['year'])
            if ref.get('volume'):
                pub_info.append(f"Vol. {ref['volume']}")
            
            if pub_info:
                ref_parts.append(f"   {', '.join(pub_info)}")
            
            reference_parts.append(" ".join(ref_parts))
            reference_parts.append("")
        
        return "\n".join(reference_parts)
    
    def save_to_file(self, document_data: Dict[str, Any], file_path: str) -> bool:
        """Save formatted Markdown to file.
        
        Args:
            document_data: Document data to save
            file_path: Path to output file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            markdown_content = self.format_document(document_data)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            logger.info(f"Successfully saved Markdown to {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving Markdown to {file_path}: {e}")
            return False
