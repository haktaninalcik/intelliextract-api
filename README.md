# IntelliExtract API

IntelliExtract is an MIT-licensed FastAPI service that extracts text from PDFs, PNGs and JPEGs and turns document text into structured JSON. Run it with OpenAI or Anthropic Claude for invoice, contract, résumé and custom-field extraction. Local text extraction and OCR work without an AI provider account.

## Quick start

Use Python 3.11 or 3.12. For image OCR, install Tesseract with English language data. On Debian or Ubuntu, use `sudo apt-get install tesseract-ocr tesseract-ocr-eng`.

```sh
git clone https://github.com/haktaninalcik/intelliextract-api.git
cd intelliextract-api
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt

umask 077
cp -n .env.example .env
python - <<'PY'
from pathlib import Path
from secrets import token_urlsafe

path = Path(".env")
lines = path.read_text().splitlines()
path.write_text("\n".join(
    "API_KEYS=" + token_urlsafe(32) if line == "API_KEYS=" else line
    for line in lines
) + "\n")
PY
```

For AI analysis, edit `.env` and set one of these configurations. Replace the placeholder with your provider API key. Restart the service after changing configuration.

| Provider | Settings | Default model |
| --- | --- | --- |
| OpenAI | `AI_PROVIDER=openai` and `OPENAI_API_KEY=<key>` | `gpt-4o-mini` |
| Anthropic | `AI_PROVIDER=anthropic` and `ANTHROPIC_API_KEY=<key>` | `claude-haiku-5-5` |

Set `AI_MODEL` to override the selected provider's default. OpenAI models must support Chat Completions JSON mode and `max_completion_tokens`. Claude models must support the Messages API. Verify availability for your API account in the provider's model catalog. [OpenAI models](https://developers.openai.com/api/docs/models) · [Claude models](https://platform.claude.com/docs/en/models/overview)

```sh
uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to see the API schema. For Docker, use the same `.env` and run `docker compose up --build --wait`. The container includes Tesseract and publishes the port on localhost.

## API examples

Open a second shell in the repository directory. Read the first configured service key from `.env`. The service key and provider key are separate credentials.

```sh
API_KEY=$(sed -n 's/^API_KEYS=\([^,]*\).*/\1/p' .env)
BASE=http://127.0.0.1:8000

curl -fsS "$BASE/api/v1/health"

curl -fsS "$BASE/api/v1/extract/text" \
  -H "X-API-Key: $API_KEY" -H 'Content-Type: application/json' \
  -d '{"text":"  Example document  "}'
```

Send an invoice as JSON using the bundled sample. This request sends the plaintext to the configured provider.

```sh
python3 -c 'import json; from pathlib import Path; print(json.dumps({"text": Path("sample_files/sample_invoice.txt").read_text()}))' |
  curl -fsS "$BASE/api/v1/analyze/invoice-text" \
    -H "X-API-Key: $API_KEY" -H 'Content-Type: application/json' --data-binary @-
```

For your own document types, define named fields and their expected types.

```sh
curl -fsS "$BASE/api/v1/analyze/custom" \
  -H "X-API-Key: $API_KEY" -H 'Content-Type: application/json' \
  -d '{
    "text": "River Bikes has 24 employees.",
    "schema": {"fields": [
      {"name":"employees","type":"number","description":"Employee count","required":true}
    ]}
  }'
```

To extract a local PDF, replace `document.pdf` with a text-based PDF on your machine.

```sh
curl -fsS "$BASE/api/v1/extract/pdf" \
  -H "X-API-Key: $API_KEY" -F 'file=@document.pdf;type=application/pdf'
```

| Method and path | Input |
| --- | --- |
| `GET /`, `GET /api/v1/health`, `GET /api/v1/info` | Public service information. Health checks process liveness. |
| `POST /api/v1/extract/text` | JSON object with `text`. |
| `POST /api/v1/extract/pdf` | One text-based PDF in the multipart field `file`. |
| `POST /api/v1/extract/image` | One PNG or JPEG in the multipart field `file`; OCR uses English. |
| `POST /api/v1/analyze/invoice` | One text-based PDF in multipart `file`, or the legacy `text` query parameter. Prefer JSON for text to keep document contents out of URLs. |
| `POST /api/v1/analyze/invoice-text`, `/api/v1/analyze/contract`, `/api/v1/analyze/resume` | JSON object with `text`. |
| `POST /api/v1/analyze/custom` | JSON object with `text` and `schema.fields`. |

Document routes require `X-API-Key`. Responses include `success`, `data`, `processing_time_ms` and `timestamp`. Analysis returns `data.extracted_data`, source metadata and a confidence score that measures field completeness. Verify extracted values against the original document before using them in decisions.

Custom schemas allow 1–30 unique field names using letters, digits and underscores, with a letter or underscore first. Field types are `string`, `number`, `boolean`, `array` and `object`. Fields are required by default. Missing source values can be `null`. Output is checked against the custom schema.

Errors have `error.code`, `error.message`, `error.details`, `status` and `timestamp`. Common HTTP statuses include `401` for an invalid or missing service key, `413` for oversized requests, `422` for invalid content, `429` for the local rate limit, `502` for invalid or failed upstream responses, `503` for unavailable configuration or provider and `504` for timeouts.

## Configuration and limits

| Setting | Default and behavior |
| --- | --- |
| `API_KEYS` | Empty. Set comma-separated high-entropy service keys. Document endpoints return `503` until configured. |
| `AI_PROVIDER` / `AI_MODEL` | `openai` / provider default. Selection applies to the deployment. |
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` | Empty. Only the configured provider's key is used. |
| `AI_TIMEOUT_SECONDS` | `30` seconds per upstream operation. |
| `AI_MAX_OUTPUT_TOKENS` | `2048`. Incomplete provider output returns an error. |
| `MAX_AI_TEXT_CHARS` | `24000`. Longer input returns an error. |
| `RATE_LIMIT_AUTHENTICATED` | `100` requests per hour per service key in each process. |
| `MAX_FILE_SIZE_MB` / `MAX_PDF_PAGES` | `10` MiB / `50` pages. |
| `CORS_ORIGINS` | Empty. Set comma-separated explicit browser origins as needed. |

JSON bodies may be up to 2 MiB and text fields up to 100,000 characters. PDF output is capped at 500,000 characters. Images are limited to 16 megapixels with a 15-second OCR timeout. Scanned PDFs require separate OCR. Rate limits reset on restart and are independent across workers. For deployments beyond localhost, use TLS, a reverse proxy with request and concurrency limits, and provider spend controls.

Local extraction does not send content to an AI service. Analysis sends document text and extraction instructions to the configured provider, with no cross-provider fallback. Review the provider's data handling terms before sending sensitive documents. See the [security policy](SECURITY.md) for deployment and reporting guidance.

## Provider validation

The OpenAI and Anthropic SDK integrations passed automated tests using mocked HTTP responses. Live API validation remains pending for both providers. The release checks cover local PDF extraction, Tesseract OCR, dependency auditing and a Docker Compose smoke test.

## Development

Install `requirements-dev.txt` with hash checking in a clean virtual environment, install Tesseract and run `python -m pytest`. The suite uses local fixtures and mocked provider HTTP responses. See [contributing](CONTRIBUTING.md), the [changelog](CHANGELOG.md) and the [roadmap](ROADMAP.md).

[MIT license](LICENSE)
