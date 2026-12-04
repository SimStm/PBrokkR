---
type: Concept
title: "Desktop app (one double-click program)"
description: "Package PBrokkR as a program that starts with a double click, without Python or a terminal."
tags: [roadmap, desktop-app, packaging, pyinstaller]
---

# Desktop app (one double-click program)

**Status:** proposed · **Priority:** 9 · **Created:** 2026-12-04 · **Updated:** 2026-12-04 · **Depends on:** — · **Origin:** owner request 2026-12-04 (bring the AskrGarden improvements to PBrokkR); not implemented in that round by decision

## Goal

A person who is not a programmer downloads one file, double-clicks it and gets the PBrokkR window. No Python, no
virtual environment, no terminal.

## What exists today

- `pbrgen serve --app` (`pbrgen/cli.py`) starts the local server and opens the page in an Edge or Chrome app-mode
  window (no address bar, own taskbar entry); it falls back to the default browser.
- The shell behaves like a desktop program: menu bar, command palette, shortcuts, dockable panels, own file dialogs
  (`web/shell.js`, `web/dock.js`, `web/dialogs.js`, `web/workspace.js`).
- User data already lives outside the program folder: the library (`pbrgen/library.py`) and the settings file.
- The server is the Python standard library; the only dependencies are numpy and Pillow.

## Proposal

1. **PyInstaller, one-folder build** (`pbrgen.spec`), entry point = `serve --app`, with `web/` and `presets/` as data
   files. One-folder starts faster than one-file and antivirus tools complain less.
2. Port: pick a free one instead of the fixed 8765; a second start focuses the running instance (lock file with the
   port in the settings folder).
3. Closing the window stops the server: the page sends a heartbeat, the server exits some seconds after the last one.
4. Read-only program folder: nothing is written next to the executable (already true: library + settings).
5. Windows first (zip, then an installer), macOS `.app` second.
6. A build script in `scripts/` and a test that the frozen build answers `/api/params` and exports one procedural
   preset with the same bytes as the source run.

## Open questions

- Embedded window (pywebview, a new dependency, WebView2 on Windows) or keep the Edge / Chrome app-mode window? The
  second needs no dependency but depends on a browser being installed.
- Code signing: an unsigned executable shows the SmartScreen warning. Who pays for the certificate?
- Where the build is made and published (GitHub Releases?), and whether it auto-updates.
- PyInstaller itself is a build-time dependency of about 20 MB plus the numpy bundle (about 60 to 90 MB output): the
  owner's agreement is needed before installing it.

## Draft acceptance

- On a Windows machine without Python: unzip, double-click, the window opens in under 5 s, a material is saved and
  exported, closing the window leaves no process behind.
- The exported bytes equal `pbrgen generate` from source for two presets.
