"""Health and info endpoints."""
import time
from fastapi import APIRouter
from app.models.responses import HealthResponse, InfoResponse, APIResponse
from app.config import settings


router = APIRouter(prefix="/api/v1", tags=["System"])

# Track service start time
SERVICE_START_TIME = time.time()


@router.get("/health", response_model=APIResponse)
async def health_check():
    """
    Health check endpoint.
    
    Returns service status, version, and uptime.
    """
    start_time = time.time()
    uptime = time.time() - SERVICE_START_TIME
    
    health_data = HealthResponse(
        status="healthy",
        version=settings.app_version,
        uptime_seconds=round(uptime, 2)
    )
    
    processing_time = (time.time() - start_time) * 1000
    
    return APIResponse(
        success=True,
        data=health_data.model_dump(),
        processing_time_ms=round(processing_time, 2)
    )


@router.get("/info", response_model=APIResponse)
async def api_info():
    """
    Get API information including available endpoints and configuration.
    """
    start_time = time.time()
    
    info_data = InfoResponse(
        name=settings.app_name,
        version=settings.app_version,
        supported_file_types=["PDF", "PNG", "JPG", "JPEG", "TXT"],
        endpoints=[
            {
                "path": "/api/v1/extract/pdf",
                "method": "POST",
                "description": "Extract text from PDF files"
            },
            {
                "path": "/api/v1/extract/text",
                "method": "POST",
                "description": "Process raw text input"
            },
            {
                "path": "/api/v1/extract/image",
                "method": "POST",
                "description": "Extract text from images using OCR"
            },
            {
                "path": "/api/v1/analyze/invoice",
                "method": "POST",
                "description": "Extract structured data from invoices"
            },
            {
                "path": "/api/v1/analyze/contract",
                "method": "POST",
                "description": "Extract structured data from contracts"
            },
            {
                "path": "/api/v1/analyze/resume",
                "method": "POST",
                "description": "Extract structured data from resumes"
            },
            {
                "path": "/api/v1/analyze/custom",
                "method": "POST",
                "description": "Extract data using custom schema"
            },
            {
                "path": "/api/v1/health",
                "method": "GET",
                "description": "Health check endpoint"
            },
            {
                "path": "/api/v1/info",
                "method": "GET",
                "description": "API information and documentation"
            }
        ],
        rate_limits={
            "authenticated": f"{settings.rate_limit_authenticated} requests/hour",
            "unauthenticated": f"{settings.rate_limit_unauthenticated} requests/hour"
        },
        max_file_size_mb=settings.max_file_size_mb
    )
    
    processing_time = (time.time() - start_time) * 1000
    
    return APIResponse(
        success=True,
        data=info_data.model_dump(),
        processing_time_ms=round(processing_time, 2)
    )
