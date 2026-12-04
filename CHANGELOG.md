# Changelog

## v2.0.0

### Added

- Anthropic Claude Messages API support alongside OpenAI, with deployment-level provider, model, timeout and output-token configuration.
- Strict API authentication, per-key rate limiting and limits on uploads, document text, OCR and PDF processing.
- Automated API tests, SDK contract tests with mocked HTTP, real local PDF and OCR tests, and GitHub Actions for tests, dependency audits and a container smoke test.

### Changed

- OpenAI remains the default provider. Analysis uses async SDK calls, returns sanitized errors and validates custom-schema output.
- Replaced PyPDF2 with pypdf. PDF responses now report `pypdf` as their extraction method.
- Switched to separate hash-locked runtime and development dependency sets. The image runs as a non-root user and Compose binds to localhost by default.
- Consolidated setup and usage instructions in the README.

### Validation

OpenAI and Anthropic SDK integrations passed mocked HTTP tests. Live API validation remains pending for both providers.

### Migration from the original API

- Set `API_KEYS` and send a valid `X-API-Key` on extraction and analysis requests. The shipped demo keys and anonymous document access have been removed.
- Update error handlers to read top-level `error` and `status`. Update upload-size handling for HTTP `413`, and provider outage and timeout handling for `502`, `503` and `504`.
- Inputs over the AI text limit now return `422`. The previous implementation silently truncated text. Send either a PDF or query text to the legacy invoice route, or use `/api/v1/analyze/invoice-text` for JSON.
- Configure explicit browser origins if using CORS. A deployment running multiple workers should enforce shared quotas at its gateway.
