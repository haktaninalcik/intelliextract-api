"""PDF text extraction service."""
import io
from typing import Tuple
from PyPDF2 import PdfReader


class PDFExtractionError(Exception):
    """Exception raised when PDF extraction fails."""
    pass


async def extract_text_from_pdf(file_content: bytes) -> Tuple[str, dict]:
    """
    Extract text from a PDF file.
    
    Args:
        file_content: PDF file content as bytes
        
    Returns:
        Tuple of (extracted_text, metadata)
        
    Raises:
        PDFExtractionError: If extraction fails
    """
    try:
        pdf_file = io.BytesIO(file_content)
        reader = PdfReader(pdf_file)
        
        # Check if PDF is encrypted
        if reader.is_encrypted:
            raise PDFExtractionError("PDF is password-protected and cannot be read")
        
        # Extract text from all pages
        text_parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        if not text_parts:
            raise PDFExtractionError("No text could be extracted from the PDF. It may be scanned or image-based.")
        
        extracted_text = "\n\n".join(text_parts)
        
        metadata = {
            "page_count": len(reader.pages),
            "file_size_bytes": len(file_content),
            "extraction_method": "PyPDF2"
        }
        
        return extracted_text, metadata
        
    except PDFExtractionError:
        raise
    except Exception as e:
        raise PDFExtractionError(f"Failed to extract text from PDF: {str(e)}")


def validate_pdf_file(content_type: str, file_size: int, max_size_bytes: int) -> None:
    """
    Validate PDF file before processing.
    
    Args:
        content_type: MIME type of the file
        file_size: Size of file in bytes
        max_size_bytes: Maximum allowed file size
        
    Raises:
        PDFExtractionError: If validation fails
    """
    if content_type not in ["application/pdf"]:
        raise PDFExtractionError(f"Invalid file type: {content_type}. Expected application/pdf")
    
    if file_size > max_size_bytes:
        max_mb = max_size_bytes / (1024 * 1024)
        actual_mb = file_size / (1024 * 1024)
        raise PDFExtractionError(
            f"File size ({actual_mb:.2f}MB) exceeds maximum allowed size ({max_mb:.2f}MB)"
        )
