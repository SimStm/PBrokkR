---
type: Concept
title: "Desktop app (one double-click program)"
description: "pbrokkr and pbrokkr-cli built with PyInstaller and released by a manual GitHub Actions workflow; delivered, with signing, macOS bundle and non-Windows desktop checks left."
tags: [roadmap, desktop-app, packaging, pyinstaller, release]
---

# Desktop app (one double-click program)

**Status:** recheck-in-future · **Priority:** — · **Created:** 2026-12-04 · **Updated:** 2026-12-04 · **Depends on:** — · **Origin:** owner request 2026-12-04 (desktop programs and releases through GitHub Actions)

## Goal

A person who is not a programmer downloads one file, double-clicks it and gets the PBrokkR window. No Python, no
virtual environment, no terminal.

## Delivered (2026-12-04)

Product doc: `knowledge/product/desktop-release.md`. Change bundle:
`knowledge/changes/2026-12-04/desktop-release-and-feedback/`.

- Two programs in one PyInstaller one-folder build (`packaging/pbrokkr.spec`): `pbrokkr` (windowed: server + app
  window, single instance, stops when the window closes) and `pbrokkr-cli` (the CLI under its release name).
- Decisions on the open questions of the proposal: keep the Edge / Chrome app-mode window (no pywebview); publish on
  GitHub Releases; no auto-update; no code signing yet; PyInstaller accepted as a build-time dependency.
- `.github/workflows/release.yml`: manual run with patch / minor / major; writes the version into the app before the
  build; builds and smoke-tests on Windows, Linux and macOS; tags and releases only when all pass.
- Acceptance checked on Windows: frozen exports byte-identical to source (7 maps of `proc_bubbles`), the frozen
  server stops 12 s after the window's goodbye.

## Leftovers

- The windowed `pbrokkr` was not double-clicked on a machine without Python (the CI smoke test runs `pbrokkr-cli`).
- Linux and macOS builds (and the macOS `.dmg` / `PBrokkR.app`) are only smoke-tested in CI, never opened on a
  desktop.
- Unsigned programs: SmartScreen and Gatekeeper warn on first start. A certificate is an owner decision.
- No auto-update. (The Windows installer and the macOS disk image came in 1.0.2, after AskrGarden's.)
