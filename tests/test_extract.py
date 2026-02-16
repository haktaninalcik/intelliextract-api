"""Tests for extraction endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "data" in data
    assert data["data"]["status"] == "healthy"


def test_api_info():
    """Test API info endpoint."""
    response = client.get("/api/v1/info")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "endpoints" in data["data"]
    assert "rate_limits" in data["data"]


def test_extract_text():
    """Test text extraction endpoint."""
    response = client.post(
        "/api/v1/extract/text",
        json={"text": "Hello world! This is a test document."}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "text" in data["data"]
    assert "metadata" in data["data"]


def test_extract_text_empty():
    """Test text extraction with empty text."""
    response = client.post(
        "/api/v1/extract/text",
        json={"text": ""}
    )
    # Should fail validation
    assert response.status_code == 422


def test_extract_pdf_invalid_file():
    """Test PDF extraction with non-PDF file."""
    response = client.post(
        "/api/v1/extract/pdf",
        files={"file": ("test.txt", b"hello world", "text/plain")}
    )
    # Should fail validation
    assert response.status_code == 422


def test_extract_image_invalid_file():
    """Test image extraction with non-image file."""
    response = client.post(
        "/api/v1/extract/image",
        files={"file": ("test.txt", b"hello world", "text/plain")}
    )
    # Should fail validation
    assert response.status_code == 422


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "documentation" in data


def test_authenticated_request():
    """Test authenticated request with valid API key."""
    response = client.post(
        "/api/v1/extract/text",
        json={"text": "Test with authentication"},
        headers={"X-API-Key": "demo-key-1"}
    )
    assert response.status_code == 200


def test_unauthenticated_request():
    """Test unauthenticated request (should still work with lower rate limit)."""
    response = client.post(
        "/api/v1/extract/text",
        json={"text": "Test without authentication"}
    )
    assert response.status_code == 200
