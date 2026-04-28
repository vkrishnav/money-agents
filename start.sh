#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND="$SCRIPT_DIR/backend"

cd "$BACKEND"

if [ ! -d venv ]; then
  echo "Creating virtualenv…"
  python3 -m venv venv
  venv/bin/pip install --quiet -r requirements.txt
fi

echo "Starting Money Agents backend on http://localhost:8090"
exec venv/bin/uvicorn server:app --port 8090 --reload
