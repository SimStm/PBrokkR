#!/usr/bin/env sh
# pbrgen wrapper for macOS, Linux and Git Bash: runs the CLI with the project venv from any folder.
ROOT="$(cd "$(dirname "$0")" && pwd)"
PY="$ROOT/.venv/bin/python"
[ -x "$PY" ] || PY="$ROOT/.venv/Scripts/python.exe"
PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}" exec "$PY" -m pbrgen "$@"
