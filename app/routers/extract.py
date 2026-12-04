"""Document extraction endpoints."""

from time import perf_counter

from fastapi import APIRouter, File, Security, UploadFile

from app.auth import DocumentRoute, api_key_header
from app.config import settings
from app.middleware import APIError
from app.models.requests import TextExtractionRequest
from app.models.responses import APIResponse, ExtractionMetadata, ExtractionResult
from app.services.ocr_service import IMAGE_FORMATS, extract_text_from_image
from app.services.pdf_service import extract_text_from_pdf

router = APIRouter(
    prefix="/api/v1/extract",
    tags=["Extract"],
    route_class=DocumentRoute,
    dependencies=[Security(api_key_header)],
)


async def read_upload(file: UploadFile, media_types) -> bytes:
    if file.content_type not in media_types:
        raise APIError(422, "INVALID_FILE_TYPE", "Unsupported upload media type.")
    content = await file.read(settings.max_file_size_bytes + 1)
    if len(content) > settings.max_file_size_bytes:
        raise APIError(413, "PAYLOAD_TOO_LARGE", "The uploaded file is too large.")
    if not content:
        raise APIError(422, "INVALID_INPUT", "The uploaded file is empty.")
    return content


async def read_pdf(file: UploadFile) -> tuple[str, dict]:
    return await extract_text_from_pdf(await read_upload(file, {"application/pdf"}))


def extraction_response(start: float, text: str, metadata: dict) -> APIResponse:
    elapsed = round((perf_counter() - start) * 1000, 2)
    result = ExtractionResult(text=text, metadata=ExtractionMetadata(processing_time_ms=elapsed, **metadata))
    return APIResponse(success=True, data=result, processing_time_ms=elapsed)


@router.post("/pdf", response_model=APIResponse)
async def extract_from_pdf(file: UploadFile = File(...)):
    """Extract text from a text-based PDF."""
    start = perf_counter()
    text, metadata = await read_pdf(file)
    return extraction_response(start, text, metadata)


@router.post("/text", response_model=APIResponse)
async def extract_from_text(request: TextExtractionRequest):
    """Return raw text with surrounding whitespace removed."""
    return extraction_response(
        perf_counter(),
        request.text,
        {
            "file_size_bytes": len(request.text.encode("utf-8")),
            "extraction_method": "direct",
        },
    )


@router.post("/image", response_model=APIResponse)
async def extract_from_image(file: UploadFile = File(...)):
    """Extract English text from a PNG or JPEG using Tesseract."""
    start = perf_counter()
    content = await read_upload(file, IMAGE_FORMATS)
    text, metadata = await extract_text_from_image(content, file.content_type)
    return extraction_response(start, text, metadata)
