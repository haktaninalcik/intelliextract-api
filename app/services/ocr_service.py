"""OCR service for image text extraction."""
import io
from typing import Tuple
from PIL import Image


class OCRError(Exception):
    """Exception raised when OCR processing fails."""
    pass


async def extract_text_from_image(file_content: bytes) -> Tuple[str, dict]:
    """
    Extract text from an image using OCR.
    
    Args:
        file_content: Image file content as bytes
        
    Returns:
        Tuple of (extracted_text, metadata)
        
    Raises:
        OCRError: If OCR processing fails
    """
    try:
        # Try to import pytesseract
        try:
            import pytesseract
        except ImportError:
            raise OCRError(
                "OCR functionality requires pytesseract and Tesseract OCR to be installed. "
                "Please install tesseract-ocr on your system: "
                "MacOS: 'brew install tesseract', "
                "Ubuntu: 'sudo apt-get install tesseract-ocr', "
                "Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki"
            )
        
        # Open image
        image = Image.open(io.BytesIO(file_content))
        
        # Perform OCR
        text = pytesseract.image_to_string(image)
        
        if not text or not text.strip():
            raise OCRError("No text could be extracted from the image")
        
        metadata = {
            "file_size_bytes": len(file_content),
            "image_size": image.size,
            "image_mode": image.mode,
            "extraction_method": "pytesseract"
        }
        
        return text.strip(), metadata
        
    except OCRError:
        raise
    except Exception as e:
        raise OCRError(f"Failed to extract text from image: {str(e)}")


def validate_image_file(content_type: str, file_size: int, max_size_bytes: int) -> None:
    """
    Validate image file before processing.
    
    Args:
        content_type: MIME type of the file
        file_size: Size of file in bytes
        max_size_bytes: Maximum allowed file size
        
    Raises:
        OCRError: If validation fails
    """
    valid_types = ["image/png", "image/jpeg", "image/jpg"]
    if content_type not in valid_types:
        raise OCRError(
            f"Invalid file type: {content_type}. Expected one of: {', '.join(valid_types)}"
        )
    
    if file_size > max_size_bytes:
        max_mb = max_size_bytes / (1024 * 1024)
        actual_mb = file_size / (1024 * 1024)
        raise OCRError(
            f"File size ({actual_mb:.2f}MB) exceeds maximum allowed size ({max_mb:.2f}MB)"
        )
