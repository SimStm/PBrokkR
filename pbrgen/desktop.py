"""Entry points of the two programs PBrokkR ships as (packaging/pbrokkr.spec, roadmap item desktop-app):

    pbrokkr       the app: starts the local server, opens its window, stops when the window is closed. A second
                  start opens a window on the running one instead of starting another server.
    pbrokkr-cli   the command line: exactly `pbrgen ...` (generate, batch, params, macros, preset, serve, mcp).

From a source checkout the launchers pbrokkr.cmd / pbrokkr.sh and pbrokkr-cli.cmd / pbrokkr-cli.sh call these too.
"""
import os
import sys

from . import cli, server
from .library import default_config_dir

DEFAULT_PORT = 8765
CLI_NAME = "pbrokkr-cli"


def _quiet_streams():
    """A windowed program has no console: sys.stdout / stderr are None, and a print would raise. Send them to a log
    file in the settings folder instead (overwritten at each start)."""
    if sys.stdout is not None and sys.stderr is not None:
        return None
    folder = default_config_dir()
    os.makedirs(folder, exist_ok=True)
    log = open(os.path.join(folder, "pbrokkr.log"), "w", encoding="utf-8", buffering=1)  # noqa: SIM115 - lives as long as the program
    sys.stdout = sys.stdout or log
    sys.stderr = sys.stderr or log
    return log


def gui_main(argv=None):
    """pbrokkr [--library DIR] [--port N]: the app in its own window."""
    import argparse
    _quiet_streams()  # before argparse, which prints --help and errors
    parser = argparse.ArgumentParser(prog="pbrokkr", description="PBrokkR: tileable PBR maps from one image.")
    parser.add_argument("--library", metavar="DIR", help="library folder for this session")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"port to try first (default {DEFAULT_PORT})")
    args = parser.parse_args(argv)
    url = server.running_instance(args.port)
    if url:
        server.open_app(url, app=True)
        return 0
    try:
        return server.serve(args.port, app=True, library=args.library, exit_when_closed=True)
    except OSError:  # the port is taken by something else: any free port will do
        return server.serve(0, app=True, library=args.library, exit_when_closed=True)


def cli_main(argv=None):
    """pbrokkr-cli ...: the command line under its program name."""
    return cli.main(argv, prog=CLI_NAME)


if __name__ == "__main__":
    sys.exit(gui_main())
