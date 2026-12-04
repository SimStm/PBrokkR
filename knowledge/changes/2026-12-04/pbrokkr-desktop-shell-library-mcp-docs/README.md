---
type: Reference
title: PBrokkR 1.0.0 — desktop shell, library, texture pack, MCP server, documentation site
description: The AskrGarden improvements brought to PBRGenerator, the product renamed to PBrokkR, an MCP server and a bilingual VitePress documentation site.
tags: [change, okf, pbrokkr, ui, library, texture-pack, mcp, docs]
---

# PBrokkR 1.0.0: desktop shell, library, texture pack, MCP server, documentation site

Origin: owner request of 2026-12-04, "bring the improvements made to AskrGarden into PBRGenerator and rename the
product to PBrokkR", extended the same day with an MCP server and a complete VitePress documentation.

## Summary

1. **Name**: the product is PBrokkR in the UI, window title, README, docs, `AGENTS.md` and knowledge. The package,
   the CLI (`pbrgen`), the launchers, file names, the manifest's `generator` and the layout / pack format ids keep
   `pbrgen`. No logo was generated.
2. **Desktop-like shell** ([`../../../product/desktop-shell.md`](../../../product/desktop-shell.md)): menu bar,
   command palette (`Ctrl+K`), shortcuts, dockable panels (a border pushes its neighbours in cascade; a tab dropped
   on a window edge takes the whole side), built-in layouts `default`, `classic` (the old arrangement, kept) and
   `compare`, user layouts saved by name as JSON with import and export.
3. **User library** ([`../../../product/library.md`](../../../product/library.md)): `<Documents>/PBrokkR` by default,
   configurable; materials by category (sub-folders, free typing plus suggestions), exports, layouts, thumbnails
   rendered at save time, `.cache`; an own file dialog; bundled presets as read-only examples.
4. **Texture pack** ([`../../../product/texture-pack.md`](../../../product/texture-pack.md)): `<prefix>.pbrpack`,
   format version 1 as read by AskrGarden; `texpack_*` parameters, `--pack [KIND]`.
5. **Smaller UX**: every setting explained from the single help source (pt + en); the export button is disabled
   while nothing changed (`POST /api/export/status`); toolbars and forms reflow by the width of their panel
   (container queries); the drag ghost and the drop highlight follow the pointer.
6. **MCP server** ([`../../../product/mcp-server.md`](../../../product/mcp-server.md)): `pbrgen mcp`, twelve
   documented tools, same bytes as the CLI.
7. **Documentation site** ([`../../../product/docs-site.md`](../../../product/docs-site.md)): `docs/site/`, VitePress,
   en + pt-BR, 30 pages per language, generated references, comparison images, MCP setup for Claude Code / Desktop,
   Codex, OpenCode, Cursor / Grok Build, Antigravity and any stdio client.
8. **Roadmap**: `desktop-app` (PyInstaller; proposed, not implemented by decision) and `web-publication` (design
   notes) filed as pending; `texture-pack-export` moved to recheck-in-future; `mcp-server`,
   `desktop-shell-and-library` and `docs-site` filed in recheck-in-future with their leftovers.
9. **Rule** `knowledge/rules/browser-tests.md`: one headless browser at a time, and tests never touch the user's
   library.

Version 1.0.0: the rename restarts the version numbers (the last PBRGenerator release was 2.0.0).

## Not brought from AskrGarden (tree-specific)

The node graph editor, growth / wind / LOD / impostor features, mesh export formats (GLB, FBX, USD), per-node
incremental rebuild and the species library have no counterpart in a single-pipeline texture tool. Only the shell,
the library model, the dialogs and the pack format crossed over, re-implemented here (no code copied).

## Behaviour changes to know

- The web "save preset" control is gone: the app saves **materials** to the library. `POST /api/presets/<name>` was
  removed; `pbrgen preset new` is unchanged.
- Web exports go to `<library>/exports/<prefix>/` instead of `out/app/exports/<prefix>/` (tests still use `out_root`).
- Session uploads live in `<library>/.cache/session/`.

## Tests

`python -m pytest -q tests`: 158 passed. `scripts/ui_smoke.py`: 24 checks.
New suites: `test_pack.py`, `test_library.py`, `test_mcp.py`, `test_layout_js.py` (+ `tests/js/check_layout.mjs`),
`test_docs.py`.

## Validation

Seen in a browser: dock, menus, palette, save and file dialogs, export + pack, fresh-export state, edge docking,
border push, saved layout, About, the three built-in layouts, the URL options `layout`, `show`, `cmd`
(screenshots `docs/images/app_*.jpg`, also in `docs/site/public/images/`).

Not seen in a browser: Preferences, Manage / Import / Export layout dialogs, dragging a library card onto the
preview, the `--app` window. Not run: the MCP server inside a real agent; a pack imported in AskrGarden's editor;
the docs site in a browser (it builds).

## Incident

Repeated smoke-test runs left headless Edge processes that froze the owner's computer. Fix: process-tree kill,
a lock file shared by the browser scripts, and the rule above.

## Issues / tasks

| Id | URL |
| --- | --- |
| playbook thread `2026-12-04-pbrokkr-melhorias-do-askrgarden-no-pbrgenerator` | `unity.playbook/projects/driver2driving/threads/` (local) |

## Affected repositories

| Repository | Change |
| --- | --- |
| `PBRGenerator` (this) | everything above |
| `TreeGenerator` (AskrGarden) | none; its `.pbrpack` reader and its docs site structure were the reference. Acceptance of a PBrokkR pack by its reader is tested from here when the checkout is present |
| `unity.playbook` | the thread file only |
