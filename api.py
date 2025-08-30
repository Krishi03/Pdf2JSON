#!/usr/bin/env python3
"""
FastAPI web interface for PDF to JSON/Markdown converter.
"""

import os
import sys
import logging
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import tempfile
import shutil

from converter import PDFConverter

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="PDF to JSON/Markdown Converter",
    description="A powerful API for converting PDF documents to structured JSON or Markdown formats using Grobid",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global converter instance
converter: Optional[PDFConverter] = None


@app.on_event("startup")
async def startup_event():
    """Initialize converter on startup."""
    global converter
    try:
        grobid_url = os.getenv("GROBID_URL", "http://localhost:8070")
        grobid_timeout = int(os.getenv("GROBID_TIMEOUT", "60"))
        converter = PDFConverter(grobid_url, grobid_timeout)
        logger.info("PDF converter initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize PDF converter: {e}")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "PDF to JSON/Markdown Converter API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "convert": "/convert",
            "health": "/health",
            "formats": "/formats",
            "status": "/status"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "pdf-converter"}


@app.get("/formats")
async def get_supported_formats():
    """Get list of supported output formats."""
    if not converter:
        raise HTTPException(status_code=503, detail="Converter not initialized")
    
    return {
        "supported_formats": converter.get_supported_formats(),
        "default_format": "json"
    }


@app.get("/status")
async def get_status():
    """Get conversion system status."""
    if not converter:
        raise HTTPException(status_code=503, detail="Converter not initialized")
    
    return converter.get_conversion_status()


@app.post("/convert")
async def convert_pdf(
    file: UploadFile = File(..., description="PDF file to convert"),
    output_format: str = Form("json", description="Output format (json or markdown)"),
    include_metadata: bool = Form(True, description="Include document metadata"),
    include_tables: bool = Form(True, description="Include tables"),
    include_references: bool = Form(True, description="Include references"),
    download: bool = Form(False, description="Return file for download")
):
    """Convert uploaded PDF to JSON or Markdown format."""
    
    if not converter:
        raise HTTPException(status_code=503, detail="Converter not initialized")
    
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    # Validate output format
    if output_format.lower() not in ['json', 'markdown']:
        raise HTTPException(status_code=400, detail="Output format must be 'json' or 'markdown'")
    
    # Check file size
    max_size = int(os.getenv("MAX_FILE_SIZE", "50")) * 1024 * 1024  # Convert MB to bytes
    file_size = 0
    
    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            # Copy uploaded file to temp file
            shutil.copyfileobj(file.file, temp_file)
            temp_file_path = temp_file.name
            file_size = os.path.getsize(temp_file_path)
        
        # Check file size
        if file_size > max_size:
            os.unlink(temp_file_path)
            raise HTTPException(
                status_code=413, 
                detail=f"File too large. Maximum size is {os.getenv('MAX_FILE_SIZE', '50')} MB"
            )
        
        # Convert PDF
        logger.info(f"Converting PDF: {file.filename} to {output_format}")
        
        if output_format.lower() == 'json':
            result = converter.convert_to_json(temp_file_path)
        else:
            # Configure markdown formatter
            from formatters.markdown_formatter import MarkdownFormatter
            markdown_formatter = MarkdownFormatter(
                include_metadata=include_metadata,
                include_tables=include_tables,
                include_references=include_references
            )
            
            # Extract document data
            document_data = converter._extract_document_data(temp_file_path)
            if document_data:
                result = markdown_formatter.format_document(document_data)
            else:
                result = None
        
        # Clean up temp file
        os.unlink(temp_file_path)
        
        if not result:
            raise HTTPException(status_code=500, detail="Failed to convert PDF")
        
        # Return result
        if download:
            # Create temporary output file
            output_ext = 'json' if output_format.lower() == 'json' else 'md'
            output_filename = f"{Path(file.filename).stem}.{output_ext}"
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=f'.{output_ext}', mode='w', encoding='utf-8') as temp_output:
                temp_output.write(result)
                temp_output_path = temp_output.name
            
            # Return file for download
            return FileResponse(
                temp_output_path,
                media_type='application/json' if output_format.lower() == 'json' else 'text/markdown',
                filename=output_filename,
                background=lambda: os.unlink(temp_output_path)  # Clean up after download
            )
        else:
            # Return content in response
            content_type = 'application/json' if output_format.lower() == 'json' else 'text/markdown'
            return JSONResponse(
                content={
                    "success": True,
                    "filename": file.filename,
                    "output_format": output_format,
                    "content": result,
                    "file_size_bytes": file_size
                },
                media_type=content_type
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error converting PDF: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.post("/convert/batch")
async def convert_batch(
    files: list[UploadFile] = File(..., description="Multiple PDF files to convert"),
    output_format: str = Form("json", description="Output format (json or markdown)"),
    include_metadata: bool = Form(True, description="Include document metadata"),
    include_tables: bool = Form(True, description="Include tables"),
    include_references: bool = Form(True, description="Include references")
):
    """Convert multiple PDFs to specified format."""
    
    if not converter:
        raise HTTPException(status_code=503, detail="Converter not initialized")
    
    # Validate output format
    if output_format.lower() not in ['json', 'markdown']:
        raise HTTPException(status_code=400, detail="Output format must be 'json' or 'markdown'")
    
    # Check number of files
    if len(files) > 10:  # Limit batch size
        raise HTTPException(status_code=400, detail="Maximum 10 files allowed per batch")
    
    results = []
    errors = []
    
    for file in files:
        try:
            # Validate file type
            if not file.filename.lower().endswith('.pdf'):
                errors.append({
                    "filename": file.filename,
                    "error": "File must be a PDF"
                })
                continue
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
                shutil.copyfileobj(file.file, temp_file)
                temp_file_path = temp_file.name
            
            # Convert PDF
            if output_format.lower() == 'json':
                result = converter.convert_to_json(temp_file_path)
            else:
                # Configure markdown formatter
                from formatters.markdown_formatter import MarkdownFormatter
                markdown_formatter = MarkdownFormatter(
                    include_metadata=include_metadata,
                    include_tables=include_tables,
                    include_references=include_references
                )
                
                # Extract document data
                document_data = converter._extract_document_data(temp_file_path)
                if document_data:
                    result = markdown_formatter.format_document(document_data)
                else:
                    result = None
            
            # Clean up temp file
            os.unlink(temp_file_path)
            
            if result:
                results.append({
                    "filename": file.filename,
                    "success": True,
                    "content": result[:1000] + "..." if len(result) > 1000 else result  # Truncate long content
                })
            else:
                errors.append({
                    "filename": file.filename,
                    "error": "Conversion failed"
                })
                
        except Exception as e:
            errors.append({
                "filename": file.filename,
                "error": str(e)
            })
    
    return {
        "batch_size": len(files),
        "successful": len(results),
        "failed": len(errors),
        "results": results,
        "errors": errors
    }


if __name__ == "__main__":
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    logger.info(f"Starting PDF converter API on {host}:{port}")
    uvicorn.run(app, host=host, port=port, log_level="info" if not debug else "debug")
