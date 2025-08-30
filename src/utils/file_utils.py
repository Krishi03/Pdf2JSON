"""
File utility functions for PDF handling and validation.
"""

import os
import hashlib
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def validate_pdf_file(file_path: str, max_size_mb: int = 50) -> Dict[str, Any]:
    """Validate a PDF file.
    
    Args:
        file_path: Path to the PDF file
        max_size_mb: Maximum file size in MB
        
    Returns:
        Dictionary with validation results
    """
    result = {
        "valid": False,
        "errors": [],
        "file_info": {}
    }
    
    try:
        # Check if file exists
        if not os.path.exists(file_path):
            result["errors"].append("File does not exist")
            return result
        
        # Get file info
        file_info = get_file_info(file_path)
        result["file_info"] = file_info
        
        # Check file extension
        if not file_path.lower().endswith('.pdf'):
            result["errors"].append("File is not a PDF")
        
        # Check file size
        max_size_bytes = max_size_mb * 1024 * 1024
        if file_info["size_bytes"] > max_size_bytes:
            result["errors"].append(f"File too large: {file_info['size_mb']:.2f} MB (max: {max_size_mb} MB)")
        
        # Check if file is readable
        try:
            with open(file_path, 'rb') as f:
                # Read first few bytes to check if it's a valid PDF
                header = f.read(4)
                if header != b'%PDF':
                    result["errors"].append("File is not a valid PDF (invalid header)")
        except Exception as e:
            result["errors"].append(f"Cannot read file: {e}")
        
        # Set valid flag
        result["valid"] = len(result["errors"]) == 0
        
    except Exception as e:
        result["errors"].append(f"Validation error: {e}")
        logger.error(f"Error validating file {file_path}: {e}")
    
    return result


def get_file_info(file_path: str) -> Dict[str, Any]:
    """Get information about a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dictionary with file information
    """
    try:
        stat = os.stat(file_path)
        
        return {
            "path": file_path,
            "name": os.path.basename(file_path),
            "size_bytes": stat.st_size,
            "size_mb": stat.st_size / (1024 * 1024),
            "size_kb": stat.st_size / 1024,
            "created": stat.st_ctime,
            "modified": stat.st_mtime,
            "accessed": stat.st_atime,
            "is_file": os.path.isfile(file_path),
            "is_readable": os.access(file_path, os.R_OK),
            "md5_hash": calculate_file_hash(file_path)
        }
    except Exception as e:
        logger.error(f"Error getting file info for {file_path}: {e}")
        return {
            "path": file_path,
            "error": str(e)
        }


def calculate_file_hash(file_path: str, algorithm: str = "md5") -> Optional[str]:
    """Calculate hash of a file.
    
    Args:
        file_path: Path to the file
        algorithm: Hash algorithm to use (md5, sha1, sha256)
        
    Returns:
        Hash string or None if failed
    """
    try:
        hash_func = getattr(hashlib, algorithm)()
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_func.update(chunk)
        
        return hash_func.hexdigest()
        
    except Exception as e:
        logger.error(f"Error calculating hash for {file_path}: {e}")
        return None


def ensure_directory_exists(directory_path: str) -> bool:
    """Ensure a directory exists, create if it doesn't.
    
    Args:
        directory_path: Path to the directory
        
    Returns:
        True if successful, False otherwise
    """
    try:
        Path(directory_path).mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Error creating directory {directory_path}: {e}")
        return False


def get_safe_filename(filename: str) -> str:
    """Convert filename to a safe version for file systems.
    
    Args:
        filename: Original filename
        
    Returns:
        Safe filename
    """
    # Remove or replace unsafe characters
    unsafe_chars = '<>:"/\\|?*'
    safe_filename = filename
    
    for char in unsafe_chars:
        safe_filename = safe_filename.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    safe_filename = safe_filename.strip(' .')
    
    # Ensure filename is not empty
    if not safe_filename:
        safe_filename = "unnamed_file"
    
    return safe_filename


def get_output_path(input_path: str, output_format: str, output_dir: Optional[str] = None) -> str:
    """Generate output file path based on input path and format.
    
    Args:
        input_path: Input file path
        output_format: Output format (json, markdown, etc.)
        output_dir: Output directory (optional)
        
    Returns:
        Output file path
    """
    input_path_obj = Path(input_path)
    
    # Generate output filename
    if output_format.lower() == "markdown":
        output_filename = f"{input_path_obj.stem}.md"
    else:
        output_filename = f"{input_path_obj.stem}.{output_format}"
    
    # Set output directory
    if output_dir:
        output_dir_obj = Path(output_dir)
        ensure_directory_exists(str(output_dir_obj))
        return str(output_dir_obj / output_filename)
    else:
        return str(input_path_obj.parent / output_filename)
