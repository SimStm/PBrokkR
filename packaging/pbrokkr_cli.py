"""PyInstaller entry point of `pbrokkr-cli` (the command line): see pbrgen/desktop.py."""
import sys

from pbrgen.desktop import cli_main

sys.exit(cli_main())
