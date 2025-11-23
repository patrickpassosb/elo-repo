"""Tests for PDF extraction service."""

import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from backend.app.services.pdf_service import extract_text_from_pdf, get_pdf_metadata


@pytest.mark.anyio
async def test_extract_text_from_pdf_success():
    """Test successful PDF text extraction."""
    # Mock PdfReader
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "Test content from page 1"
    
    mock_reader = MagicMock()
    mock_reader.pages = [mock_page]
    
    with patch("backend.app.services.pdf_service.PdfReader", return_value=mock_reader):
        with patch("backend.app.services.pdf_service.Path.exists", return_value=True):
            with patch("backend.app.services.pdf_service.Path.suffix", ".pdf"):
                text = await extract_text_from_pdf("test.pdf")
                
                assert "Test content from page 1" in text
                assert "Página 1" in text


@pytest.mark.anyio
async def test_extract_text_from_pdf_file_not_found():
    """Test PDF extraction with non-existent file."""
    with pytest.raises(ValueError, match="PDF file not found"):
        await extract_text_from_pdf("/nonexistent/file.pdf")


@pytest.mark.anyio
async def test_get_pdf_metadata():
    """Test PDF metadata extraction."""
    mock_metadata = {
        "/Title": "Test Document",
        "/Author": "Test Author"
    }
    
    mock_reader = MagicMock()
    mock_reader.metadata = mock_metadata
    mock_reader.pages = [MagicMock(), MagicMock()]
    mock_reader.is_encrypted = False
    
    with patch("backend.app.services.pdf_service.PdfReader", return_value=mock_reader):
        metadata = await get_pdf_metadata("test.pdf")
        
        assert metadata["title"] == "Test Document"
        assert metadata["author"] == "Test Author"
        assert metadata["pages"] == 2
        assert metadata["encrypted"] is False
