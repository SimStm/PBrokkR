---
type: Concept
title: "Desktop shell, dockable panels and user library"
description: "Menu bar, command palette, dock layout with saved layouts, library folder with categories and thumbnails; delivered, some dialogs not yet seen in a browser."
tags: [roadmap, desktop-shell, dock, library, ui]
---

# Desktop shell, dockable panels and user library

**Status:** recheck-in-future · **Priority:** — · **Created:** 2026-12-04 · **Updated:** 2026-12-04 · **Depends on:** — · **Origin:** owner request 2026-12-04 (AskrGarden improvements)

## Goal

The app behaves like a desktop program and keeps the user's work in a folder the user chooses.

## Delivered (2026-12-04)

Product docs: `knowledge/product/desktop-shell.md`, `knowledge/product/library.md`. Code: `web/shell.js`,
`web/dock.js`, `web/layout.js`, `web/dialogs.js`, `web/library.js`, `web/workspace.js`, `web/api.js`,
`pbrgen/library.py`, `pbrgen/thumbnail.py`, new routes in `pbrgen/server.py`. Tests: `tests/test_library.py`,
`tests/test_layout_js.py` (+ `tests/js/check_layout.mjs`), `scripts/ui_smoke.py` (24 checks).

## Leftovers

Not seen in a browser (covered by unit tests only, or not at all):

- the Preferences dialog (changing the library folder from the interface);
- Manage layouts (rename, delete), Import layout and Export layout dialogs;
- dragging a library card onto the 3D preview;
- the `serve --app` window on a machine without Edge (falls back to the default browser by code);
- macOS and Linux: the default `Documents` folder and "Open the library folder" (`/api/reveal`) were only run on
  Windows.

Owner decisions pending:

- the web "save preset" button was replaced by "Save material" (library); presets in `presets/` are now read-only
  examples in the app. `pbrgen preset new` still writes there;
- the default library is `<Documents>/PBrokkR`, with its `.cache` inside it (on the system drive for most people);
- bundled examples that need an input image show a letter instead of a thumbnail.
