#!/usr/bin/env sh
# PBrokkR app from a source checkout (macOS, Linux, Git Bash): its own window; the server stops when it is closed.
ROOT="$(cd "$(dirname "$0")" && pwd)"
PY="$ROOT/.venv/bin/python"
[ -x "$PY" ] || PY="$ROOT/.venv/Scripts/python.exe"
PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}" exec "$PY" -m pbrgen.desktop "$@"
