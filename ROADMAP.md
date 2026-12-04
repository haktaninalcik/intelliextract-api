# Roadmap

## After v2.0.0

- Validate both provider integrations against their live APIs with a synthetic invoice. The v2.0.0 checks exercised the SDKs with mocked HTTP responses.
- Collect synthetic fixtures for common invoice and contract layouts, and add regression cases for extraction quality.
- Evaluate provider-native structured outputs for compatible models while retaining the API's provider-independent response shape.
- Evaluate scanned-PDF OCR under strict resource limits before exposing it to API clients.
- Add shared rate-limiting and deployment examples if multi-worker deployments need them.

The sequence depends on maintainer capacity and feedback from users and contributors.
