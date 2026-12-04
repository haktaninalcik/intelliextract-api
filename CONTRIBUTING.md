# Contributing

Open an issue for a bug or proposed API change. For bugs, include the endpoint, provider and model when relevant, expected behavior, and a minimal synthetic fixture. Report security issues through the process in [SECURITY.md](SECURITY.md).

## Local development

Use Python 3.11 or 3.12 and install Tesseract with English language data as described in the README.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --require-hashes -r requirements-dev.txt
python -m pip check
ruff check .
ruff format --check .
python -m pytest --cov=app --cov-report=term-missing --cov-fail-under=90
```

Tests use synthetic documents and mock provider HTTP calls. Keep tests independent of live credentials and model output. Update the README and changelog for API contract, security or deployment changes.

When updating dependencies, edit the relevant `.in` files and regenerate both hash-locked files with uv. Audit both locks and run the test suite before opening a pull request.

```sh
uv pip compile --upgrade --python-version 3.11 --universal --generate-hashes --no-annotate --no-header requirements.in -o requirements.txt
uv pip compile --upgrade --python-version 3.11 --universal --generate-hashes --no-annotate --no-header requirements-dev.in -o requirements-dev.txt
python -m pip_audit --disable-pip --require-hashes -r requirements.txt
python -m pip_audit --disable-pip --require-hashes -r requirements-dev.txt
```

Submit a focused pull request against `main` with the change, its test results and any migration steps. Contributions are covered by the repository's [MIT license](LICENSE).
