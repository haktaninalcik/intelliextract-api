from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.config import settings
from app.main import app
from tests.conftest import TEST_KEY

TEXT_PATH = "/api/v1/extract/text"


def test_authentication_runs_before_body_parsing():
    with TestClient(app) as client:
        for headers in ({}, {"X-API-Key": "incorrect"}, {"X-API-Key": "demo-key-1"}):
            response = client.post(
                TEXT_PATH, content=b"{", headers=headers | {"Content-Type": "application/json"}
            )
            assert response.status_code == 401
            assert response.headers["WWW-Authenticate"] == "ApiKey"


def test_no_keys_fails_closed(client, monkeypatch):
    monkeypatch.setattr(settings, "api_keys", SecretStr("demo-key-1,demo-key-2,demo-key-3"))
    assert client.post(TEXT_PATH, json={"text": "sample"}).status_code == 503
    assert client.get("/api/v1/health").status_code == 200


def test_rate_limit_is_per_key(client, monkeypatch):
    monkeypatch.setattr(settings, "api_keys", SecretStr(f"{TEST_KEY},separate-test-key"))
    monkeypatch.setattr(settings, "rate_limit_authenticated", 1)
    assert client.post(TEXT_PATH, json={"text": "sample"}).status_code == 200
    blocked = client.post(TEXT_PATH, json={"text": "sample"})
    assert blocked.status_code == 429
    assert 0 < int(blocked.headers["Retry-After"]) <= 3601
    assert blocked.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"
    assert (
        client.post(
            TEXT_PATH, headers={"X-API-Key": "separate-test-key"}, json={"text": "sample"}
        ).status_code
        == 200
    )


@pytest.mark.parametrize("known_length", [True, False])
def test_body_limit_enforced_with_or_without_length(client, known_length):
    headers = {"Content-Type": "application/json"}
    data = b'{"text":"' + b"x" * (2 * 1024 * 1024) + b'"}'
    content = data if known_length else iter([data[:1024], data[1024:]])
    response = client.post(TEXT_PATH, content=content, headers=headers)
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"


@pytest.mark.parametrize("oversize", [1, 100_000])
def test_file_limit_and_multipart_limit(client, monkeypatch, oversize):
    monkeypatch.setattr(settings, "max_file_size_mb", 1)
    response = client.post(
        "/api/v1/extract/pdf",
        files={
            "file": ("sample.pdf", b"x" * (1024 * 1024 + oversize), "application/pdf"),
        },
    )
    assert response.status_code == 413


def test_validation_does_not_echo_inputs(client):
    marker = "private document marker"
    response = client.post("/api/v1/extract/text", json={"text": {"private": marker}})
    assert response.status_code == 422
    assert marker not in response.text


def test_unhandled_exception_is_sanitized(client, caplog):
    with patch("app.routers.extract.extraction_response", side_effect=ValueError("private document marker")):
        response = client.post(TEXT_PATH, json={"text": "example"})
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_SERVER_ERROR"
    assert "private document marker" not in response.text + caplog.text


def test_rejects_multiple_multipart_uploads(client):
    part = ("file", ("sample.pdf", b"%PDF-1.7", "application/pdf"))
    response = client.post("/api/v1/extract/pdf", files=[part, part])
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "BAD_REQUEST"


def test_rejects_oversized_streamed_multipart(client, monkeypatch):
    monkeypatch.setattr(settings, "max_file_size_mb", 1)
    header = b'--testing\r\nContent-Disposition: form-data; name="file"; filename="sample.pdf"\r\n'
    header += b"Content-Type: application/pdf\r\n\r\n"
    body = iter([header, b"x" * (1024 * 1024 + 65_536), b"\r\n--testing--\r\n"])
    response = client.post(
        "/api/v1/extract/pdf", content=body, headers={"Content-Type": "multipart/form-data; boundary=testing"}
    )
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"
