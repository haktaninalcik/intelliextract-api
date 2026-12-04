from io import BytesIO

import pytesseract
import pytest
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfWriter

from app.config import settings


@pytest.mark.parametrize(
    ("path", "field"),
    [("/", "version"), ("/api/v1/health", "data"), ("/api/v1/info", "data"), ("/openapi.json", "paths")],
)
def test_public_routes(client, path, field):
    response = client.get(path, headers={"X-API-Key": ""})
    assert response.status_code == 200
    assert field in response.json()
    assert "X-Process-Time" in response.headers


def test_openapi_api_key(client):
    schema = client.get("/openapi.json").json()
    assert schema["components"]["securitySchemes"]["APIKeyHeader"]["name"] == "X-API-Key"
    assert schema["paths"]["/api/v1/extract/pdf"]["post"]["security"] == [{"APIKeyHeader": []}]


def test_extract_text(client):
    response = client.post("/api/v1/extract/text", json={"text": "  örnek!\n "})
    assert response.status_code == 200
    text = response.json()["data"]
    assert text["text"] == "örnek!"
    assert text["metadata"]["file_size_bytes"] == 7


@pytest.mark.parametrize("payload", [{}, {"text": 3}, {"text": " \n "}, {"text": "x" * 100001}])
def test_rejects_invalid_text(client, payload):
    response = client.post("/api/v1/extract/text", json=payload)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_INPUT"


def test_valid_pdf(client, text_pdf):
    response = client.post("/api/v1/extract/pdf", files={"file": ("text.pdf", text_pdf, "application/pdf")})
    assert response.status_code == 200
    assert response.json()["data"]["text"] == "Example invoice PDF"
    assert response.json()["data"]["metadata"]["page_count"] == 1


@pytest.mark.parametrize(
    ("path", "mime", "content", "code"),
    [
        ("pdf", "text/plain", b"hello", "INVALID_FILE_TYPE"),
        ("pdf", "application/pdf", b"", "INVALID_INPUT"),
        ("pdf", "application/pdf", b"%PDF-1.7\ninvalid", "EXTRACTION_FAILED"),
        ("image", "image/png", b"invalid", "EXTRACTION_FAILED"),
    ],
)
def test_invalid_upload(client, path, mime, content, code):
    response = client.post(f"/api/v1/extract/{path}", files={"file": ("sample", content, mime)})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == code


@pytest.mark.parametrize(
    ("pages", "encrypted", "expected"),
    [
        (1, True, "EXTRACTION_FAILED"),
        (1, False, "EXTRACTION_FAILED"),
        (2, False, "DOCUMENT_TOO_LONG"),
    ],
)
def test_pdf_limits(client, monkeypatch, pages, encrypted, expected):
    monkeypatch.setattr(settings, "max_pdf_pages", 1)
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=100, height=100)
    if encrypted:
        writer.encrypt("local-test-password")
    output = BytesIO()
    writer.write(output)
    response = client.post(
        "/api/v1/extract/pdf",
        files={
            "file": ("sample.pdf", output.getvalue(), "application/pdf"),
        },
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == expected


def image_fixture(format="PNG"):
    with Image.new("RGB", (500, 140), "white") as image:
        font = ImageFont.load_default(size=60)
        ImageDraw.Draw(image).text((15, 15), "INVOICE 123", fill="black", font=font)
        output = BytesIO()
        image.save(output, format=format)
        return output.getvalue()


@pytest.mark.parametrize(("format", "mime"), [("PNG", "image/png"), ("JPEG", "image/jpeg")])
def test_real_ocr(client, format, mime):
    response = client.post("/api/v1/extract/image", files={"file": ("image", image_fixture(format), mime)})
    assert response.status_code == 200
    assert "INVOICE 123" in response.json()["data"]["text"]


def test_ocr_mime_mismatch(client):
    response = client.post("/api/v1/extract/image", files={"file": ("image", image_fixture(), "image/jpeg")})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_FILE_TYPE"


@pytest.mark.parametrize(
    ("error", "status", "code"),
    [
        (pytesseract.TesseractNotFoundError(), 503, "OCR_UNAVAILABLE"),
        (RuntimeError("private backend exception"), 504, "OCR_TIMEOUT"),
    ],
)
def test_ocr_errors(client, monkeypatch, error, status, code):
    def fail(*args, **kwargs):
        raise error

    monkeypatch.setattr(pytesseract, "image_to_string", fail)
    response = client.post("/api/v1/extract/image", files={"file": ("image", image_fixture(), "image/png")})
    assert response.status_code == status
    assert response.json()["error"]["code"] == code
    assert "private backend exception" not in response.text
