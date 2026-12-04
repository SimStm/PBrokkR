"""PyInstaller entry point of `pbrokkr` (the app window): see pbrgen/desktop.py."""
import sys

from pbrgen.desktop import gui_main

sys.exit(gui_main())
