#!/usr/bin/env bash
# One command for the live demo: build the web app (if needed) and serve everything on :8000.
# Works offline: all data is local. Open http://127.0.0.1:8000
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -d web/dist ] || [ -n "$(find web/src -newer web/dist/index.html -print -quit 2>/dev/null)" ]; then
  npm --prefix web run build >/dev/null
fi
exec .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port "${PORT:-8000}"
