import json
from contextlib import contextmanager
from unittest.mock import patch

import httpx2
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.config import settings
from app.main import app
from app.services import ai_service
from tests.conftest import TEST_KEY


@pytest.fixture
def fake_provider(monkeypatch):
    @contextmanager
    def make(
        provider="openai", content='{"total": 12}', upstream_status=200, stop_reason=None, timeout=False
    ):
        monkeypatch.setattr(settings, "ai_provider", provider)
        monkeypatch.setattr(settings, "ai_model", "test-selected-model")
        monkeypatch.setattr(settings, f"{provider}_api_key", SecretStr("test-provider-key"))
        requests = []

        async def transport(request):
            requests.append((request, json.loads(request.content)))
            if timeout:
                raise httpx2.ReadTimeout("private provider timeout", request=request)
            if upstream_status != 200:
                return httpx2.Response(upstream_status, json={"error": {"message": "private upstream error"}})
            if provider == "openai":
                body = {
                    "id": "completion",
                    "model": "test-selected-model",
                    "object": "chat.completion",
                    "created": 1,
                    "choices": [
                        {
                            "index": 0,
                            "finish_reason": stop_reason or "stop",
                            "message": {"content": content, "role": "assistant"},
                        }
                    ],
                }
            else:
                body = {
                    "id": "message",
                    "model": "test-selected-model",
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "text", "text": content}],
                    "stop_reason": stop_reason or "end_turn",
                    "usage": {"input_tokens": 3, "output_tokens": 4},
                }
            return httpx2.Response(200, json=body)

        module, sdk = (
            (ai_service.openai, "AsyncOpenAI")
            if provider == "openai"
            else (ai_service.anthropic, "AsyncAnthropic")
        )
        constructor = getattr(module, sdk)

        def build_client(**kwargs):
            return constructor(
                **kwargs,
                http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(transport)),
            )

        with patch.object(module, sdk, side_effect=build_client):
            with TestClient(app, headers={"X-API-Key": TEST_KEY}) as client:
                yield client, requests

    return make


@pytest.mark.parametrize("provider", ["openai", "anthropic"])
@pytest.mark.parametrize("route", ["invoice-text", "contract", "resume"])
def test_analysis_sdk_request_and_response(fake_provider, provider, route):
    with fake_provider(provider) as (client, requests):
        response = client.post(f"/api/v1/analyze/{route}", json={"text": "Total due is 12."})
    assert response.status_code == 200
    assert response.json()["data"]["extracted_data"] == {"total": 12}
    assert response.json()["data"]["confidence"] == 1.0
    [(request, body)] = requests
    assert body["model"] == "test-selected-model"
    assert body["messages"][-1]["content"] == "Total due is 12."
    if provider == "openai":
        assert request.url.path.endswith("/chat/completions")
        assert request.headers["Authorization"] == "Bearer test-provider-key"
        assert body["max_completion_tokens"] == settings.ai_max_output_tokens
        assert "untrusted source material" in body["messages"][0]["content"]
    else:
        assert request.url.path.endswith("/messages")
        assert request.headers["Authorization"] == "Bearer test-provider-key"
        assert body["max_tokens"] == settings.ai_max_output_tokens
        assert "untrusted source material" in body["system"]


def test_invoice_file_and_legacy_query(fake_provider, text_pdf):
    with fake_provider() as (client, requests):
        path = "/api/v1/analyze/invoice"
        assert client.post(path).status_code == 400
        assert client.post(path, params={"text": "Invoice example"}).status_code == 200
        upload = {"file": ("invoice.pdf", text_pdf, "application/pdf")}
        assert client.post(path, params={"text": "Invoice"}, files=upload).status_code == 400
        response = client.post(path, files=upload)
    assert response.status_code == 200
    assert len(requests) == 2
    assert response.json()["data"]["metadata"]["page_count"] == 1
    assert requests[1][1]["messages"][-1]["content"] == "Example invoice PDF"


FIELD = {"name": "total", "type": "number", "description": "Invoice total"}


@pytest.mark.parametrize(
    ("content", "status"),
    [
        ('{"total": 12}', 200),
        ('{"total": null}', 200),
        ('{"total": true}', 502),
        ('{"total": "12"}', 502),
        ("{}", 502),
        ('{"total": 12, "extra": 1}', 502),
    ],
)
def test_custom_schema_output(fake_provider, content, status):
    with fake_provider("anthropic", content=content) as (client, requests):
        response = client.post("/api/v1/analyze/custom", json={"text": "12", "schema": {"fields": [FIELD]}})
    assert response.status_code == status
    assert '"additionalProperties": false' in requests[0][1]["system"]


@pytest.mark.parametrize(
    "fields", [[], [FIELD, FIELD], [FIELD | {"type": "fake"}], [FIELD | {"name": "bad name"}]]
)
def test_invalid_custom_fields_do_not_call_provider(fake_provider, fields):
    with fake_provider() as (client, requests):
        response = client.post("/api/v1/analyze/custom", json={"text": "12", "schema": {"fields": fields}})
    assert response.status_code == 422
    assert requests == []


@pytest.mark.parametrize(
    "content", ["invalid", "[]", '{"total": NaN}', '{"total": 1e450}', '{"total":"\\ud800"}']
)
def test_invalid_provider_output(fake_provider, content):
    with fake_provider(content=content) as (client, _):
        response = client.post("/api/v1/analyze/invoice-text", json={"text": "12"})
    assert response.status_code == 502
    assert response.json()["error"]["code"] == "INVALID_AI_OUTPUT"


@pytest.mark.parametrize(("provider", "stop_reason"), [("openai", "length"), ("anthropic", "max_tokens")])
def test_incomplete_output_rejected(fake_provider, provider, stop_reason):
    with fake_provider(provider, stop_reason=stop_reason) as (client, _):
        response = client.post("/api/v1/analyze/invoice-text", json={"text": "12"})
    assert response.status_code == 502


@pytest.mark.parametrize(
    ("status", "expected", "code"),
    [
        (401, 503, "AI_UNAVAILABLE"),
        (429, 503, "AI_UNAVAILABLE"),
        (500, 502, "AI_PROVIDER_ERROR"),
    ],
)
def test_provider_errors_hide_upstream_details(fake_provider, status, expected, code):
    with fake_provider("anthropic", upstream_status=status) as (client, requests):
        response = client.post("/api/v1/analyze/invoice-text", json={"text": "12"})
    assert response.status_code == expected
    assert response.json()["error"]["code"] == code
    assert "private upstream error" not in response.text
    assert len(requests) == 1


def test_provider_timeout(fake_provider):
    with fake_provider(timeout=True) as (client, _):
        response = client.post("/api/v1/analyze/invoice-text", json={"text": "12"})
    assert response.status_code == 504
    assert "private provider timeout" not in response.text


def test_missing_key_leaves_local_extraction_available(client):
    assert client.post("/api/v1/analyze/invoice-text", json={"text": "12"}).status_code == 503
    assert client.post("/api/v1/extract/text", json={"text": "12"}).status_code == 200


def test_analysis_does_not_truncate_documents(fake_provider, monkeypatch):
    monkeypatch.setattr(settings, "max_ai_text_chars", 1000)
    with fake_provider() as (client, requests):
        response = client.post("/api/v1/analyze/invoice-text", json={"text": "x" * 1001})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "DOCUMENT_TOO_LONG"
    assert requests == []


def test_default_models_and_explicit_override(monkeypatch):
    monkeypatch.setattr(settings, "ai_model", "")
    monkeypatch.setattr(settings, "ai_provider", "openai")
    assert settings.model == "gpt-4o-mini"
    monkeypatch.setattr(settings, "ai_provider", "anthropic")
    assert settings.model == "claude-haiku-5-5"
    monkeypatch.setattr(settings, "ai_model", "my-model")
    assert settings.model == "my-model"
