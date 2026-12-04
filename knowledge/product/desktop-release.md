---
type: Concept
title: "Desktop programs and the release workflow"
description: "pbrokkr and pbrokkr-cli built with PyInstaller, window presence, single instance, and the manual GitHub Actions release that versions, builds, tags and publishes."
tags: [desktop-app, packaging, pyinstaller, release, github-actions, versioning]
---

# Desktop programs and the release workflow

## The two programs

| Program | Entry point | Console | What it does |
| --- | --- | --- | --- |
| `pbrokkr` | `pbrgen/desktop.py` `gui_main` | no (windowed) | starts the local server and opens the app window; stops when the window is closed |
| `pbrokkr-cli` | `pbrgen/desktop.py` `cli_main` | yes | `pbrgen/cli.py` under the program name `pbrokkr-cli` (generate, batch, params, macros, preset, serve, mcp) |

From source the same entry points run through `pbrokkr.cmd` / `pbrokkr.sh` (pythonw, no console on Windows) and
`pbrokkr-cli.cmd` / `pbrokkr-cli.sh`. `pbrgen.cmd` / `pbrgen.sh` / `python -m pbrgen` stay as aliases; AskrGarden
calls them and its contract (`tests/test_askrgarden_contract.py`) is unchanged. `pbrokkr-cli --version` prints
`PBrokkR <version>`. The web app's "Copy CLI" writes `pbrokkr-cli generate ...`.

### Window lifecycle (`pbrokkr`)

- **Single instance:** `server.running_instance(port)` asks `/api/settings` on the port (8765 by default). If PBrokkR
  answers, a new window opens on it and the second process exits. A port held by another program makes it serve on
  a free port (port 0).
- **Presence:** the page posts `/api/heartbeat` at load and every 15 s, and `navigator.sendBeacon('/api/bye')` on
  `pagehide` (`web/workspace.js`). With `exit_when_closed` (`pbrokkr`, or `pbrokkr-cli serve --exit-when-closed`)
  `server.watch_presence` stops the server 10 s after a goodbye not followed by a heartbeat (a reload sends one at
  once), after 150 s without a heartbeat (background windows throttle timers), or 180 s after start when no page ever
  connected. A plain `serve` ignores presence.
- **No console:** a windowed program has `sys.stdout` = None; `desktop._quiet_streams` (called before argparse) sends
  stdout / stderr to `<config dir>/pbrokkr.log` (`%APPDATA%\PBrokkR` on Windows), overwritten at each start.
- The window is Edge / Chrome in app mode (`server.open_app`), else the default browser. No embedded webview.

### Frozen layout

`packaging/pbrokkr.spec` builds both programs into one folder (`dist/pbrokkr/`) sharing `_internal/` (Python, numpy,
Pillow, `web/`, `presets/`). `PROJECT_ROOT` in `cli.py` / `server.py` resolves to `_internal`, so web files and the
bundled presets are found exactly as from source. Nothing is written in the program folder: the library and the
settings live elsewhere (`pbrgen/library.py`). The folder is about 70 MB on Windows. Verified on Windows
(2026-12-04): seven maps of `proc_bubbles` from the frozen `pbrokkr-cli` are byte-identical to the source run, and
the frozen server stops 12 s after `/api/bye`.

Local build (build-time dependency `requirements-build.txt`, PyInstaller 6.22.3; config in `.cache/pyinstaller`):

```powershell
$env:PYINSTALLER_CONFIG_DIR = "$PWD\.cache\pyinstaller"
.venv\Scripts\python -m PyInstaller --noconfirm --clean packaging\pbrokkr.spec
```

## Release workflow (`.github/workflows/release.yml`)

Manual only (`workflow_dispatch`, input `bump`: patch / minor / major). Nothing runs on push.

1. **version** (`scripts/release.py next`): no `v*` tag yet → the version already in `pbrgen/__init__.py` (so the
   first release was 1.0.0 whatever the bump); otherwise the highest tag, compared numerically, bumped. Fails if the
   tag exists.
2. **build** on `windows-latest`, `ubuntu-latest`, `macos-latest` (arm64): `release.py apply <v>` writes the version
   into `pbrgen/__init__.py` (the About dialog, the status bar, `--version`, the MCP server info and the feedback
   `appVersion` all read it) before the build; pytest (Windows and Linux); PyInstaller; smoke test (`--version`
   equals `PBrokkR <v>`, `params --json`, a procedural `generate`); zip `pbrokkr-<v>-<platform>.zip` holding the
   folder `pbrokkr-<v>-<platform>/` plus `README.md` copied from `packaging/README.md`; uploaded as a workflow
   artifact. That README is for users of the programs only (what is in the folder, first start, the app, the CLI,
   MCP, settings); the repository is private, so the repository README, source and build steps and licence notes
   never go into a release (`tests/test_release.py`). Next to it go the PATH scripts of `packaging/path/`:
   `add-to-path.cmd` / `remove-from-path.cmd` (+ `add-to-path.ps1`) on Windows, `add-to-path.sh` on macOS and
   Linux (user PATH only, no administrator; details in the OKF bundle `2026-12-04/desktop-release-and-feedback`).
   Both programs carry the PBrokkR icon (`packaging/pbrokkr.ico` / `.icns`, from `scripts/make_brand_assets.py`).
3. **release**, only when every build passed: `release.py apply` again, commit `Release v<v>` to the branch the
   workflow ran on (when anything changed), annotated tag `v<v>`, push both, then `gh release create` with the zips,
   `SHA256SUMS.txt` and the CHANGELOG section of `<v>` as notes (`release.py notes`).

`release.py apply` turns the `## [Unreleased]` notes into `## [<v>] - <date>` and leaves a fresh `Nothing yet.`; a
version that already has a section is left as it is; an empty Unreleased becomes "Maintenance release". The workflow
token needs `contents: write` (declared in the workflow; the repository default is read-only). The repository is
private, so Actions minutes count (macOS at 10x).

Tests: `tests/test_release.py` (bump, first-release rule, numeric tag order, CHANGELOG rewrite and notes).

## Open points

Code signing (SmartScreen / Gatekeeper warnings), a macOS `.app` bundle, an installer, auto-update, and opening the
Linux and macOS builds on a desktop are not done: roadmap item `recheck-in-future/desktop-app`.
