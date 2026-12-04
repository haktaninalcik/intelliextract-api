"""Text extraction from PNG and JPEG images using Tesseract."""

from io import BytesIO

import pytesseract
from anyio import to_thread
from PIL import Image, UnidentifiedImageError

from app.middleware import APIError
from app.services.pdf_service import document_workers

MAX_IMAGE_PIXELS = 16_000_000
OCR_TIMEOUT_SECONDS = 15
IMAGE_FORMATS = {"image/png": "PNG", "image/jpeg": "JPEG", "image/jpg": "JPEG"}


def _extract(file_content: bytes, expected_format: str) -> tuple[str, dict]:
    try:
        with Image.open(BytesIO(file_content), formats=["PNG", "JPEG"]) as image:
            if image.format != expected_format:
                raise APIError(
                    422, "INVALID_FILE_TYPE", "Image content does not match the declared file type."
                )
            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise APIError(422, "IMAGE_TOO_LARGE", "The image exceeds the pixel limit.")
            with image.convert("RGB") as decoded:
                text = pytesseract.image_to_string(decoded, lang="eng", timeout=OCR_TIMEOUT_SECONDS).strip()
    except pytesseract.TesseractNotFoundError:
        raise APIError(503, "OCR_UNAVAILABLE", "Tesseract OCR is unavailable.") from None
    except pytesseract.TesseractError:
        raise APIError(422, "EXTRACTION_FAILED", "Could not read text from the image.") from None
    except RuntimeError:
        raise APIError(504, "OCR_TIMEOUT", "Image OCR did not finish in time.") from None
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError):
        raise APIError(422, "EXTRACTION_FAILED", "The upload is not a readable PNG or JPEG image.") from None
    if not text:
        raise APIError(422, "EXTRACTION_FAILED", "The image has no extractable text.")
    return text, {"file_size_bytes": len(file_content), "extraction_method": "pytesseract"}


async def extract_text_from_image(file_content: bytes, content_type: str) -> tuple[str, dict]:
    return await to_thread.run_sync(
        _extract, file_content, IMAGE_FORMATS[content_type], limiter=document_workers
    )
