#!/usr/bin/env sh
# PBrokkR command line from a source checkout (macOS, Linux, Git Bash): the same program as the released pbrokkr-cli.
ROOT="$(cd "$(dirname "$0")" && pwd)"
PY="$ROOT/.venv/bin/python"
[ -x "$PY" ] || PY="$ROOT/.venv/Scripts/python.exe"
PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}" exec "$PY" -c "import sys; from pbrgen.desktop import cli_main; sys.exit(cli_main())" "$@"
