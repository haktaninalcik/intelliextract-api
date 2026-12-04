#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [[ ! -f .env ]]; then
    printf '%s\n' 'Copy .env.example to .env and set API_KEYS before starting.' >&2
    exit 1
fi
if [[ ! -x .venv/bin/uvicorn ]]; then
    printf '%s\n' 'Install requirements.txt into .venv as described in the README.' >&2
    exit 1
fi
exec .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log "$@"
