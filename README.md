# PDF to JSON/Markdown Converter

Simple tool to convert PDFs to JSON or Markdown format.

## What it does

- Converts PDF files to JSON or Markdown
- Extracts text, headings, tables, and metadata
- Has both command line and web interface
- Uses Grobid for PDF processing

## Quick start

1. Start the services:
```bash
docker-compose up -d
```

2. Convert a PDF:
```bash
python cli.py convert uploads\your_file.pdf --output-format json
```

3. Or use the web API:
```bash
python api.py
# Then go to http://localhost:8000
```

## Files

- `cli.py` - Command line tool
- `api.py` - Web server
- `uploads/` - Put PDFs here
- `outputs/` - Converted files go here

## Requirements

- Python 3.8+
- Docker
- PDF files to convert


