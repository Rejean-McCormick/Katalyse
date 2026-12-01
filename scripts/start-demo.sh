#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
export KATALYSE_MODE=demo
export KATALYSE_DEMO_TOKEN="${KATALYSE_DEMO_TOKEN:-$(python -c 'import secrets;print(secrets.token_urlsafe(32))')}"
export KATALYSE_REVIEWER_TOKEN="${KATALYSE_REVIEWER_TOKEN:-$(python -c 'import secrets;print(secrets.token_urlsafe(32))')}"
printf 'Local demo researcher token: %s\nLocal demo reviewer token: %s\n' "$KATALYSE_DEMO_TOKEN" "$KATALYSE_REVIEWER_TOKEN"
export PYTHONPATH=backend
python -m katalyse.worker &
worker_pid=$!
trap 'kill "$worker_pid" 2>/dev/null || true' EXIT INT TERM
python -m uvicorn katalyse.api:app --host 127.0.0.1 --port 8000
