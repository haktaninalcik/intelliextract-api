"""AI-powered document analysis endpoints."""

from time import perf_counter
from typing import Annotated

from fastapi import APIRouter, Depends, File, Query, Security, UploadFile

from app.auth import DocumentRoute, api_key_header
from app.middleware import APIError
from app.models.requests import AnalysisRequest, CustomAnalysisRequest, DocumentText
from app.models.responses import AnalysisResult, APIResponse, ExtractionMetadata
from app.routers.extract import read_pdf
from app.services.ai_service import AIService, get_ai_service

router = APIRouter(
    prefix="/api/v1/analyze",
    tags=["Analyze"],
    route_class=DocumentRoute,
    dependencies=[Security(api_key_header)],
)
Service = Annotated[AIService, Depends(get_ai_service)]


async def analyze(
    service: AIService,
    text: str,
    document_type: str,
    start: float,
    metadata: dict | None = None,
    custom_schema: dict | None = None,
) -> APIResponse:
    data = await service.extract_structured_data(text, document_type, custom_schema)
    elapsed = round((perf_counter() - start) * 1000, 2)
    if metadata is None:
        metadata = {"file_size_bytes": len(text.encode("utf-8")), "extraction_method": "direct"}
    result = AnalysisResult(
        document_type=document_type,
        extracted_data=data,
        confidence=service.calculate_confidence(data),
        metadata=ExtractionMetadata(processing_time_ms=elapsed, **metadata),
    )
    return APIResponse(success=True, data=result, processing_time_ms=elapsed)


@router.post("/invoice", response_model=APIResponse)
async def analyze_invoice(
    service: Service,
    file: Annotated[UploadFile | None, File()] = None,
    text: Annotated[DocumentText | None, Query()] = None,
):
    """Analyze a text-based PDF or the legacy text query parameter."""
    start = perf_counter()
    if (file is None) == (text is None):
        raise APIError(400, "INVALID_INPUT", "Provide either a PDF file or invoice text.")
    if file is not None:
        extracted, metadata = await read_pdf(file)
        return await analyze(service, extracted, "invoice", start, metadata)
    return await analyze(service, text, "invoice", start)


@router.post("/invoice-text", response_model=APIResponse)
async def analyze_invoice_from_text(request: AnalysisRequest, service: Service):
    """Analyze invoice text supplied as JSON."""
    return await analyze(service, request.text, "invoice", perf_counter())


@router.post("/contract", response_model=APIResponse)
async def analyze_contract(request: AnalysisRequest, service: Service):
    """Extract fields from contract text."""
    return await analyze(service, request.text, "contract", perf_counter())


@router.post("/resume", response_model=APIResponse)
async def analyze_resume(request: AnalysisRequest, service: Service):
    """Extract fields from résumé text."""
    return await analyze(service, request.text, "resume", perf_counter())


@router.post("/custom", response_model=APIResponse)
async def analyze_custom(request: CustomAnalysisRequest, service: Service):
    """Extract caller-defined fields from text."""
    return await analyze(
        service,
        request.text,
        "custom",
        perf_counter(),
        custom_schema=request.extraction_schema.output_schema(),
    )
