from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from app.auth import limiter
from app.config import settings
from app.main import app

TEST_KEY = "test-key-for-local-test-suite"


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch):
    monkeypatch.setattr(settings, "api_keys", SecretStr(TEST_KEY))
    monkeypatch.setattr(settings, "openai_api_key", SecretStr(""))
    monkeypatch.setattr(settings, "anthropic_api_key", SecretStr(""))
    limiter.storage.reset()
    yield
    limiter.storage.reset()


@pytest.fixture
def client():
    with TestClient(app, headers={"X-API-Key": TEST_KEY}) as test_client:
        yield test_client


@pytest.fixture
def text_pdf():
    writer = PdfWriter()
    page = writer.add_blank_page(width=500, height=500)
    page[NameObject("/Resources")] = DictionaryObject(
        {
            NameObject("/Font"): DictionaryObject(
                {
                    NameObject("/F1"): DictionaryObject(
                        {
                            NameObject("/Type"): NameObject("/Font"),
                            NameObject("/Subtype"): NameObject("/Type1"),
                            NameObject("/BaseFont"): NameObject("/Helvetica"),
                        }
                    )
                }
            )
        }
    )
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 18 Tf 20 40 Td (Example invoice PDF) Tj ET")
    page.replace_contents(stream)
    output = BytesIO()
    writer.write(output)
    return output.getvalue()
