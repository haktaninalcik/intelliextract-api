# Roadmap

## Release acceptance

- Review the provider and authentication changes in a pull request.
- Confirm GitHub Actions for both Python versions, the dependency audit and the container smoke test.
- Run a small live smoke test with a synthetic invoice on each provider using maintainer-owned credentials. Record the model and result without logging secrets or document content.
- Tag the reviewed commit and publish release notes with migration steps.

## After the first release

- Collect synthetic fixtures for common invoice and contract layouts, and add regression cases for extraction quality.
- Evaluate provider-native structured outputs for compatible models while retaining the API's provider-independent response shape.
- Evaluate scanned-PDF OCR under strict resource limits before exposing it to API clients.
- Add shared rate-limiting and deployment examples if multi-worker deployments need them.

The sequence depends on maintainer capacity and feedback from users and contributors.
