"""Bounded text extraction from text-based PDFs."""

from io import BytesIO

from anyio import CapacityLimiter, to_thread
from pypdf import PdfReader
from pypdf.errors import PyPdfError

from app.config import settings
from app.middleware import APIError

document_workers = CapacityLimiter(2)
MAX_PDF_TEXT_CHARS = 500_000


def _extract(file_content: bytes) -> tuple[str, dict]:
    if b"%PDF-" not in file_content[:1024]:
        raise APIError(422, "EXTRACTION_FAILED", "The upload is not a readable PDF.")
    try:
        reader = PdfReader(BytesIO(file_content))
        if reader.is_encrypted:
            raise APIError(422, "EXTRACTION_FAILED", "Password-protected PDFs are unsupported.")
        page_count = len(reader.pages)
        if page_count > settings.max_pdf_pages:
            raise APIError(422, "DOCUMENT_TOO_LONG", "The PDF exceeds the configured page limit.")

        text_size = 0
        parts = []
        for page in reader.pages:
            text = (page.extract_text() or "").strip()
            if text:
                text_size += len(text) + (2 if parts else 0)
                if text_size > MAX_PDF_TEXT_CHARS:
                    raise APIError(422, "DOCUMENT_TOO_LONG", "The PDF exceeds the extracted text limit.")
                parts.append(text)
    except APIError:
        raise
    except (PyPdfError, ValueError, OSError, OverflowError, RecursionError, KeyError, TypeError, IndexError):
        raise APIError(422, "EXTRACTION_FAILED", "The upload is not a readable PDF.") from None

    if not parts:
        raise APIError(422, "EXTRACTION_FAILED", "The PDF has no extractable text.")
    return "\n\n".join(parts), {
        "page_count": page_count,
        "file_size_bytes": len(file_content),
        "extraction_method": "pypdf",
    }


async def extract_text_from_pdf(file_content: bytes) -> tuple[str, dict]:
    return await to_thread.run_sync(_extract, file_content, limiter=document_workers)
