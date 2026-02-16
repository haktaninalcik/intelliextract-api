"""Document extraction endpoints."""
import time
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends
from app.models.requests import TextExtractionRequest
from app.models.responses import APIResponse, ExtractionResult, ExtractionMetadata, ErrorResponse, ErrorDetail
from app.services.pdf_service import extract_text_from_pdf, validate_pdf_file, PDFExtractionError
from app.services.ocr_service import extract_text_from_image, validate_image_file, OCRError
from app.auth import verify_api_key
from app.config import settings
from datetime import datetime


router = APIRouter(prefix="/api/v1/extract", tags=["Extract"])


@router.post("/pdf", response_model=APIResponse)
async def extract_from_pdf(
    file: UploadFile = File(..., description="PDF file to extract text from"),
    auth: dict = Depends(verify_api_key)
):
    """
    Extract text from a PDF file.
    
    Accepts a PDF file upload and extracts all text content.
    
    - **file**: PDF file (max 10MB)
    
    Returns extracted text with metadata including page count and file size.
    """
    start_time = time.time()
    
    try:
        # Read file content
        content = await file.read()
        
        # Validate file
        validate_pdf_file(
            file.content_type,
            len(content),
            settings.max_file_size_bytes
        )
        
        # Extract text
        text, metadata = await extract_text_from_pdf(content)
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        metadata["processing_time_ms"] = round(processing_time, 2)
        
        # Build response
        result = ExtractionResult(
            text=text,
            metadata=ExtractionMetadata(
                file_size_bytes=metadata["file_size_bytes"],
                page_count=metadata["page_count"],
                extraction_method=metadata["extraction_method"],
                processing_time_ms=metadata["processing_time_ms"]
            )
        )
        
        return APIResponse(
            success=True,
            data=result.model_dump(),
            processing_time_ms=round(processing_time, 2)
        )
        
    except PDFExtractionError as e:
        error_response = ErrorResponse(
            error=ErrorDetail(
                code="EXTRACTION_FAILED",
                message=str(e),
                details=None
            ),
            status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            timestamp=datetime.utcnow()
        )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error_response.model_dump()
        )
    except Exception as e:
        error_response = ErrorResponse(
            error=ErrorDetail(
                code="EXTRACTION_FAILED",
                message=f"Failed to process PDF: {str(e)}",
                details=None
            ),
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            timestamp=datetime.utcnow()
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )


@router.post("/text", response_model=APIResponse)
async def extract_from_text(
    request: TextExtractionRequest,
    auth: dict = Depends(verify_api_key)
):
    """
    Process raw text input.
    
    Accepts plain text and returns it normalized and cleaned.
    
    - **text**: Raw text content to process
    """
    start_time = time.time()
    
    # Clean and normalize text
    text = request.text.strip()
    
    # Calculate processing time
    processing_time = (time.time() - start_time) * 1000
    
    # Build response
    result = ExtractionResult(
        text=text,
        metadata=ExtractionMetadata(
            file_size_bytes=len(text.encode('utf-8')),
            page_count=None,
            extraction_method="direct",
            processing_time_ms=round(processing_time, 2)
        )
    )
    
    return APIResponse(
        success=True,
        data=result.model_dump(),
        processing_time_ms=round(processing_time, 2)
    )


@router.post("/image", response_model=APIResponse)
async def extract_from_image(
    file: UploadFile = File(..., description="Image file to extract text from using OCR"),
    auth: dict = Depends(verify_api_key)
):
    """
    Extract text from an image using OCR.
    
    Accepts PNG, JPG, or JPEG images and extracts text using Tesseract OCR.
    
    - **file**: Image file (max 10MB)
    
    **Note**: Requires Tesseract OCR to be installed on the system.
    """
    start_time = time.time()
    
    try:
        # Read file content
        content = await file.read()
        
        # Validate file
        validate_image_file(
            file.content_type,
            len(content),
            settings.max_file_size_bytes
        )
        
        # Extract text using OCR
        text, metadata = await extract_text_from_image(content)
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        metadata["processing_time_ms"] = round(processing_time, 2)
        
        # Build response
        result = ExtractionResult(
            text=text,
            metadata=ExtractionMetadata(
                file_size_bytes=metadata["file_size_bytes"],
                page_count=None,
                extraction_method=metadata["extraction_method"],
                processing_time_ms=metadata["processing_time_ms"]
            )
        )
        
        return APIResponse(
            success=True,
            data=result.model_dump(),
            processing_time_ms=round(processing_time, 2)
        )
        
    except OCRError as e:
        error_response = ErrorResponse(
            error=ErrorDetail(
                code="EXTRACTION_FAILED",
                message=str(e),
                details=None
            ),
            status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            timestamp=datetime.utcnow()
        )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error_response.model_dump()
        )
    except Exception as e:
        error_response = ErrorResponse(
            error=ErrorDetail(
                code="EXTRACTION_FAILED",
                message=f"Failed to process image: {str(e)}",
                details=None
            ),
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            timestamp=datetime.utcnow()
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_response.model_dump()
        )
