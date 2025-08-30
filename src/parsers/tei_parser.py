"""
TEI XML parser for extracting structured content from Grobid output.
"""

from typing import Dict, List, Any, Optional
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)


class TEIParser:
    """Parser for TEI XML output from Grobid."""
    
    def __init__(self, tei_content: str):
        """Initialize TEI parser with XML content.
        
        Args:
            tei_content: TEI XML content as string
        """
        self.soup = BeautifulSoup(tei_content, 'xml')
    
    def extract_metadata(self) -> Dict[str, Any]:
        """Extract document metadata from TEI header.
        
        Returns:
            Dictionary containing metadata
        """
        metadata = {}
        
        try:
            # Extract title
            title_elem = self.soup.find('title')
            if title_elem:
                metadata['title'] = title_elem.get_text(strip=True)
            
            # Extract authors
            authors = []
            author_elems = self.soup.find_all('author')
            for author in author_elems:
                pers_name = author.find('persName')
                if pers_name:
                    forename = pers_name.find('forename')
                    surname = pers_name.find('surname')
                    if forename and surname:
                        authors.append(f"{forename.get_text(strip=True)} {surname.get_text(strip=True)}")
                    elif surname:
                        authors.append(surname.get_text(strip=True))
            metadata['authors'] = authors
            
            # Extract abstract
            abstract_elem = self.soup.find('abstract')
            if abstract_elem:
                metadata['abstract'] = abstract_elem.get_text(strip=True)
            
            # Extract keywords
            keywords = []
            keyword_elems = self.soup.find_all('term')
            for keyword in keyword_elems:
                keywords.append(keyword.get_text(strip=True))
            metadata['keywords'] = keywords
            
            # Extract publication info
            publication_stmt = self.soup.find('publicationStmt')
            if publication_stmt:
                publisher = publication_stmt.find('publisher')
                if publisher:
                    metadata['publisher'] = publisher.get_text(strip=True)
                
                date = publication_stmt.find('date')
                if date:
                    metadata['publication_date'] = date.get_text(strip=True)
            
        except Exception as e:
            logger.error(f"Error extracting metadata: {e}")
        
        return metadata
    
    def extract_sections(self) -> List[Dict[str, Any]]:
        """Extract document sections and structure.
        
        Returns:
            List of section dictionaries
        """
        sections = []
        
        try:
            # Find the main text body
            body = self.soup.find('body')
            if not body:
                return sections
            
            # Process all div elements (sections)
            divs = body.find_all('div')
            for div in divs:
                section = self._process_section(div)
                if section:
                    sections.append(section)
                    
        except Exception as e:
            logger.error(f"Error extracting sections: {e}")
        
        return sections
    
    def _process_section(self, div_elem) -> Optional[Dict[str, Any]]:
        """Process a single section div element.
        
        Args:
            div_elem: BeautifulSoup element representing a section
            
        Returns:
            Section dictionary or None if invalid
        """
        try:
            # Get section title
            title = ""
            head = div_elem.find('head')
            if head:
                title = head.get_text(strip=True)
            
            # Get section level based on type attribute or nesting
            level = 1
            if div_elem.get('type'):
                type_attr = div_elem.get('type')
                if 'section' in type_attr.lower():
                    level = 2
                elif 'subsection' in type_attr.lower():
                    level = 3
            
            # Extract paragraph content
            paragraphs = []
            p_elems = div_elem.find_all('p')
            for p in p_elems:
                text = p.get_text(strip=True)
                if text:
                    paragraphs.append(text)
            
            # Process subsections
            subsections = []
            sub_divs = div_elem.find_all('div', recursive=False)
            for sub_div in sub_divs:
                sub_section = self._process_section(sub_div)
                if sub_section:
                    subsections.append(sub_section)
            
            # Create section object
            section = {
                'level': level,
                'title': title,
                'content': ' '.join(paragraphs),
                'paragraphs': paragraphs,
                'subsections': subsections
            }
            
            return section
            
        except Exception as e:
            logger.error(f"Error processing section: {e}")
            return None
    
    def extract_tables(self) -> List[Dict[str, Any]]:
        """Extract tables from the document.
        
        Returns:
            List of table dictionaries
        """
        tables = []
        
        try:
            table_elems = self.soup.find_all('table')
            for table in table_elems:
                table_data = self._process_table(table)
                if table_data:
                    tables.append(table_data)
                    
        except Exception as e:
            logger.error(f"Error extracting tables: {e}")
        
        return tables
    
    def _process_table(self, table_elem) -> Optional[Dict[str, Any]]:
        """Process a single table element.
        
        Args:
            table_elem: BeautifulSoup table element
            
        Returns:
            Table dictionary or None if invalid
        """
        try:
            # Extract table caption
            caption = ""
            caption_elem = table_elem.find('caption')
            if caption_elem:
                caption = caption_elem.get_text(strip=True)
            
            # Extract table rows
            rows = []
            row_elems = table_elem.find_all('row')
            for row in row_elems:
                cells = []
                cell_elems = row.find_all('cell')
                for cell in cell_elems:
                    cells.append(cell.get_text(strip=True))
                if cells:
                    rows.append(cells)
            
            if rows:
                return {
                    'caption': caption,
                    'rows': rows,
                    'num_rows': len(rows),
                    'num_cols': len(rows[0]) if rows else 0
                }
            
        except Exception as e:
            logger.error(f"Error processing table: {e}")
        
        return None
    
    def extract_references(self) -> List[Dict[str, Any]]:
        """Extract references from the document.
        
        Returns:
            List of reference dictionaries
        """
        references = []
        
        try:
            # Look for bibliography section
            bibl_list = self.soup.find('listBibl')
            if bibl_list:
                bibl_items = bibl_list.find_all('biblStruct')
                for item in bibl_items:
                    ref = self._process_reference(item)
                    if ref:
                        references.append(ref)
                        
        except Exception as e:
            logger.error(f"Error extracting references: {e}")
        
        return references
    
    def _process_reference(self, bibl_elem) -> Optional[Dict[str, Any]]:
        """Process a single reference element.
        
        Args:
            bibl_elem: BeautifulSoup bibliography element
            
        Returns:
            Reference dictionary or None if invalid
        """
        try:
            ref = {}
            
            # Extract title
            title_elem = bibl_elem.find('title')
            if title_elem:
                ref['title'] = title_elem.get_text(strip=True)
            
            # Extract authors
            authors = []
            author_elems = bibl_elem.find_all('author')
            for author in author_elems:
                pers_name = author.find('persName')
                if pers_name:
                    forename = pers_name.find('forename')
                    surname = pers_name.find('surname')
                    if forename and surname:
                        authors.append(f"{forename.get_text(strip=True)} {surname.get_text(strip=True)}")
                    elif surname:
                        authors.append(surname.get_text(strip=True))
            ref['authors'] = authors
            
            # Extract publication info
            imprint = bibl_elem.find('imprint')
            if imprint:
                publisher = imprint.find('publisher')
                if publisher:
                    ref['publisher'] = publisher.get_text(strip=True)
                
                date = imprint.find('date')
                if date:
                    ref['year'] = date.get_text(strip=True)
                
                bibl_scope = imprint.find('biblScope')
                if bibl_scope:
                    ref['volume'] = bibl_scope.get_text(strip=True)
            
            return ref if ref else None
            
        except Exception as e:
            logger.error(f"Error processing reference: {e}")
            return None
