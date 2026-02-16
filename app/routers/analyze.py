"""AI-powered document analysis endpoints."""
import time
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends
from app.models.requests import AnalysisRequest, CustomAnalysisRequest
from app.models.responses import APIResponse, AnalysisResult, ExtractionMetadata, ErrorResponse, ErrorDetail
from app.services.pdf_service import extract_text_from_pdf, validate_pdf_file, PDFExtractionError
from app.services.ai_service import get_ai_service, AIProcessingError
from app.auth import verify_api_key
from app.config import settings
from datetime import datetime


router = APIRouter(prefix="/api/v1/analyze", tags=["Analyze"])


@router.post("/invoice", response_model=APIResponse)
async def analyze_invoice(
    file: UploadFile = File(None, description="PDF invoice file"),
    text: str = None,
    auth: dict = Depends(verify_api_key)
):
    """
    Extract structured data from an invoice.
    
    Accepts either a PDF file or raw text containing invoice data.
    Returns structured invoice information including line items, totals, and vendor/client details.
    
    - **file**: Invoice PDF file (optional if text provided)
    - **text**: Raw invoice text (optional if file provided)
    """
    start_time = time.time()
    
    try:
        # Extract text from source
        if file:
            content = await file.read()
            validate_pdf_file(file.content_type, len(content), settings.max_file_size_bytes)
            document_text, metadata = await extract_text_from_pdf(content)
            extraction_method = metadata["extraction_method"]
            file_size = metadata["file_size_bytes"]
            page_count = metadata.get("page_count")
        elif text:
            document_text = text
            extraction_method = "direct"
            file_size = len(text.encode('utf-8'))
            page_count = None
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Either 'file' or 'text' must be provided"
            )
        
        # Get AI service and extract structured data
        ai_svc = await get_ai_service()
        extracted_data = await ai_svc.extract_structured_data(document_text, "invoice")
        confidence = ai_svc.calculate_confidence(extracted_data)
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        
        # Build response
        result = AnalysisResult(
            document_type="invoice",
            extracted_data=extracted_data,
            confidence=confidence,
            warnings=[],
            metadata=ExtractionMetadata(
                file_size_bytes=file_size,
                page_count=page_count,
                extraction_method=extraction_method,
                processing_time_ms=round(processing_time, 2)
            )
        )
        
        return APIResponse(
            success=True,
            data=result.model_dump(),
            processing_time_ms=round(processing_time, 2)
        )
        
    except (PDFExtractionError, AIProcessingError) as e:
        error_response = ErrorResponse(
            error=ErrorDetail(
                code="AI_PROCESSING_ERROR" if isinstance(e, AIProcessingError) else "EXTRACTION_FAILED",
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


@router.post("/invoice-text", response_model=APIResponse)
async def analyze_invoice_from_text(
    request: AnalysisRequest,
    auth: dict = Depends(verify_api_key)
):
    """
    Extract structured data from invoice text.
    
    Accepts raw text containing invoice data.
    """
    start_time = time.time()
    
    try:
        # Get AI service and extract structured data
        ai_svc = await get_ai_service()
        extracted_data = await ai_svc.extract_structured_data(request.text, "invoice")
        confidence = ai_svc.calculate_confidence(extracted_data)
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        
        # Build response
        result = AnalysisResult(
            document_type="invoice",
            extracted_data=extracted_data,
            confidence=confidence,
            warnings=[],
            metadata=ExtractionMetadata(
                file_size_bytes=len(request.text.encode('utf-8')),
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
        
    except AIProcessingError as e:
        error_response = ErrorResponse(
            error=ErrorDetail(
                code="AI_PROCESSING_ERROR",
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


@router.post("/contract", response_model=APIResponse)
async def analyze_contract(
    request: AnalysisRequest,
    auth: dict = Depends(verify_api_key)
):
    """
    Extract structured data from a contract.
    
    Analyzes legal contracts and extracts key terms, parties, dates, obligations, and more.
    """
    start_time = time.time()
    
    try:
        # Get AI service and extract structured data
        ai_svc = await get_ai_service()
        extracted_data = await ai_svc.extract_structured_data(request.text, "contract")
        confidence = ai_svc.calculate_confidence(extracted_data)
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        
        # Build response
        result = AnalysisResult(
            document_type="contract",
            extracted_data=extracted_data,
            confidence=confidence,
            warnings=[],
            metadata=ExtractionMetadata(
                file_size_bytes=len(request.text.encode('utf-8')),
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
        
    except AIProcessingError as e:
        error_response = ErrorResponse(
            error=ErrorDetail(
                code="AI_PROCESSING_ERROR",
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


@router.post("/resume", response_model=APIResponse)
async def analyze_resume(
    request: AnalysisRequest,
    auth: dict = Depends(verify_api_key)
):
    """
    Extract structured data from a resume/CV.
    
    Analyzes resumes and extracts contact info, work experience, education, skills, and more.
    """
    start_time = time.time()
    
    try:
        # Get AI service and extract structured data
        ai_svc = await get_ai_service()
        extracted_data = await ai_svc.extract_structured_data(request.text, "resume")
        confidence = ai_svc.calculate_confidence(extracted_data)
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        
        # Build response
        result = AnalysisResult(
            document_type="resume",
            extracted_data=extracted_data,
            confidence=confidence,
            warnings=[],
            metadata=ExtractionMetadata(
                file_size_bytes=len(request.text.encode('utf-8')),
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
        
    except AIProcessingError as e:
        error_response = ErrorResponse(
            error=ErrorDetail(
                code="AI_PROCESSING_ERROR",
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


@router.post("/custom", response_model=APIResponse)
async def analyze_custom(
    request: CustomAnalysisRequest,
    auth: dict = Depends(verify_api_key)
):
    """
    Extract data using a custom schema.
    
    Allows you to define your own extraction schema with custom fields.
    The AI will extract data according to your specifications.
    """
    start_time = time.time()
    
    try:
        # Build custom schema for AI
        custom_schema = {
            "type": "object",
            "properties": {
                field.name: {
                    "type": field.type,
                    "description": field.description
                }
                for field in request.schema.fields
            },
            "required": [field.name for field in request.schema.fields if field.required]
        }
        
        # Get AI service and extract structured data
        ai_svc = await get_ai_service()
        extracted_data = await ai_svc.extract_structured_data(
            request.text,
            "custom",
            custom_schema
        )
        confidence = ai_svc.calculate_confidence(extracted_data)
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000
        
        # Build response
        result = AnalysisResult(
            document_type="custom",
            extracted_data=extracted_data,
            confidence=confidence,
            warnings=[],
            metadata=ExtractionMetadata(
                file_size_bytes=len(request.text.encode('utf-8')),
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
        
    except AIProcessingError as e:
        error_response = ErrorResponse(
            error=ErrorDetail(
                code="AI_PROCESSING_ERROR",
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
