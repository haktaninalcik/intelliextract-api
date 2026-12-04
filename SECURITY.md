# Security policy

## Reporting a vulnerability

Use GitHub's [private vulnerability reporting form](https://github.com/haktaninalcik/intelliextract-api/security/advisories/new) if available. If the form is unavailable, open an issue asking the maintainer for a private contact method and keep vulnerability details out of that issue.

Send the affected revision or version, impact and enough information to reproduce the problem safely. Use synthetic documents and redact credentials and personal data. Coordinate public disclosure with the maintainer so a fix can be prepared.

## Supported versions

Security fixes target the latest stable release and `main`. Before the first tagged release, fixes target `main`.

## Deployment

- Generate unique service API keys and store service and provider credentials in a secret manager or protected environment file. Rotate any key that may have been exposed.
- Use TLS and disable URL and body logging for document requests. The legacy invoice query parameter can expose document text in proxies or access logs. Use the JSON endpoint for invoice text.
- Limit request sizes, concurrent requests, time spent receiving uploads and API spend at the deployment boundary. The built-in per-process rate limiter resets on restart and has no shared backing store.
- Treat uploaded files and model output as untrusted. Container deployment uses a non-root user and local temporary storage for processing. Apply resource limits and keep Tesseract, the container base and the Python packages patched.
- Analysis shares document text with the chosen AI provider. Screen source documents for sensitive content and validate extracted fields before downstream use.
