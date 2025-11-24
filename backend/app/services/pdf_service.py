"""PDF text extraction service for document processing."""

import logging
from pathlib import Path
from typing import Optional

from pypdf import PdfReader

from backend.app.core.logging import get_logger

logger = get_logger(__name__)


async def extract_text_from_pdf(file_path: str, max_pages: Optional[int] = None) -> str:
    """
    Extract text from a PDF file.
    
    Args:
        file_path: Path to the PDF file
        max_pages: Maximum number of pages to extract (None = all pages)
        
    Returns:
        Extracted text as a string
        
    Raises:
        ValueError: If PDF cannot be read or is empty
    """
    try:
        path = Path(file_path)
        if not path.exists():
            raise ValueError(f"PDF file not found: {file_path}")
        
        if not path.suffix.lower() == '.pdf':
            raise ValueError(f"File is not a PDF: {file_path}")
        
        logger.info(f"Extracting text from PDF: {path.name}")
        
        reader = PdfReader(file_path)
        total_pages = len(reader.pages)
        
        if total_pages == 0:
            raise ValueError("PDF has no pages")
        
        # Limit pages if specified
        pages_to_extract = min(total_pages, max_pages) if max_pages else total_pages
        
        logger.info(f"PDF has {total_pages} pages, extracting {pages_to_extract}")
        
        # Extract text from each page
        extracted_text = []
        for i in range(pages_to_extract):
            page = reader.pages[i]
            text = page.extract_text()
            if text.strip():
                extracted_text.append(f"--- Página {i + 1} ---\n{text}")
        
        if not extracted_text:
            raise ValueError("No text could be extracted from PDF (might be scanned/image-based)")
        
        full_text = "\n\n".join(extracted_text)
        
        logger.info(f"Successfully extracted {len(full_text)} characters from {pages_to_extract} pages")
        
        return full_text
        
    except Exception as e:
        logger.error(f"Failed to extract PDF text: {e}", exc_info=True)
        raise ValueError(f"Erro ao processar PDF: {str(e)}")


async def get_pdf_metadata(file_path: str) -> dict:
    """
    Extract metadata from a PDF file.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Dictionary with PDF metadata
    """
    try:
        reader = PdfReader(file_path)
        metadata = reader.metadata or {}
        
        return {
            "title": metadata.get("/Title", "Sem título"),
            "author": metadata.get("/Author", "Desconhecido"),
            "pages": len(reader.pages),
            "encrypted": reader.is_encrypted,
        }
    except Exception as e:
        logger.warning(f"Failed to extract PDF metadata: {e}")
        return {
            "title": "Erro ao ler metadados",
            "author": "Desconhecido",
            "pages": 0,
            "encrypted": False,
        }


async def extract_text_from_pptx(file_path: str, max_slides: Optional[int] = None) -> str:
    """
    Extract text from a PPTX file.
    """
    try:
        from pptx import Presentation
        
        path = Path(file_path)
        if not path.exists():
            raise ValueError(f"PPTX file not found: {file_path}")
            
        prs = Presentation(file_path)
        slides_to_extract = min(len(prs.slides), max_slides) if max_slides else len(prs.slides)
        
        extracted_text = []
        for i, slide in enumerate(prs.slides[:slides_to_extract]):
            slide_text = []
            # Extract title
            if slide.shapes.title and slide.shapes.title.text:
                slide_text.append(f"Título: {slide.shapes.title.text}")
                
            # Extract other text
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text and shape != slide.shapes.title:
                    slide_text.append(shape.text)
            
            if slide_text:
                content = "\\n".join(slide_text)
                extracted_text.append(f"--- Slide {i + 1} ---\\n{content}")
                
        return "\\n\\n".join(extracted_text)
        
    except Exception as e:
        logger.error(f"Failed to extract PPTX text: {e}", exc_info=True)
        raise ValueError(f"Erro ao processar PPTX: {str(e)}")
