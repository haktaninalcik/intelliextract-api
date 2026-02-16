"""Response models for API endpoints."""
from pydantic import BaseModel, Field
from typing import Any, Optional, List
from datetime import datetime


class ErrorDetail(BaseModel):
    """Error detail structure."""
    code: str = Field(..., description="Error code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Any] = Field(None, description="Additional error details")


class ErrorResponse(BaseModel):
    """Standardized error response."""
    error: ErrorDetail
    status: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": {
                    "code": "EXTRACTION_FAILED",
                    "message": "Failed to extract text from PDF",
                    "details": None
                },
                "status": 422,
                "timestamp": "2026-02-16T10:00:00Z"
            }
        }


class APIResponse(BaseModel):
    """Generic API response wrapper."""
    success: bool = Field(..., description="Whether the request was successful")
    data: Any = Field(..., description="Response data")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ExtractionMetadata(BaseModel):
    """Metadata about the extraction process."""
    file_size_bytes: Optional[int] = None
    page_count: Optional[int] = None
    extraction_method: str
    processing_time_ms: float


class ExtractionResult(BaseModel):
    """Result from text extraction."""
    text: str = Field(..., description="Extracted text")
    metadata: ExtractionMetadata = Field(..., description="Extraction metadata")


class AnalysisResult(BaseModel):
    """Result from AI analysis."""
    document_type: str = Field(..., description="Type of document analyzed")
    extracted_data: dict = Field(..., description="Structured extracted data")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score (0-1)")
    warnings: List[str] = Field(default_factory=list, description="Any warnings during extraction")
    metadata: ExtractionMetadata = Field(..., description="Processing metadata")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    uptime_seconds: float = Field(..., description="Service uptime in seconds")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class InfoResponse(BaseModel):
    """API information response."""
    name: str
    version: str
    supported_file_types: List[str]
    endpoints: List[dict]
    rate_limits: dict
    max_file_size_mb: int
