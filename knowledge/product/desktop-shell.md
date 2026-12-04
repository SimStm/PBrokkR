---
type: Reference
title: Desktop shell and dock layout
description: Menu bar, command palette, shortcuts, dockable panels, built-in and saved layouts of the web app.
tags: [product, web-app, shell, dock, layout]
---

# Desktop shell and dock layout

The web app is laid out like a desktop program. Everything is vanilla ES modules; no package is installed.

## Modules

| File | Role |
| --- | --- |
| `web/layout.js` | The layout as a pure tree (no DOM): `split` nodes (`dir` row / col, `sizes`, `children`) and `tabs` nodes (`tabs`, `active`). `resizeAt`, `dockPanel`, `dockPanelAtEdge`, `removePanel`, `dropTargetAt`, `dropRect`, `checkLayout`, the built-in layouts |
| `web/dock.js` | Draws the tree and turns pointer drags into layout changes. Panel elements are moved between groups, never rebuilt, so the WebGL canvas and scroll positions survive |
| `web/shell.js` | Commands (id, title, shortcut, enabled), the menu bar, the command palette, keyboard shortcuts |
| `web/dialogs.js` | Modal dialogs, the file dialog (`/api/browse`) and the save-material dialog |
| `web/library.js` | The Library panel |
| `web/workspace.js` | Wires it together: panels, commands, menus, flows (open, save, export folder, preferences, layouts), status bar, URL options |
| `web/api.js` | `fetch` helpers for the JSON API |

## Behaviour

- **Commands** are the one list behind the menus, the palette (`Ctrl+K`) and the shortcuts; a command that is not
  possible now is shown disabled in all three.
- **Borders**: dragging a border takes space from the neighbour first, then from the next block, down to a minimum
  of 8 % each (`resizeAt`).
- **Docking**: a tab dropped on a tab bar joins that group at the pointed position; on a side of a group it splits
  that group; on the edge of the window it takes that whole side (25 % of a row, 30 % of a column,
  `dockPanelAtEdge`). The highlighted area and the ghost follow the real pointer.
- **Layouts**: built-in `default`, `classic` (the arrangement before PBrokkR 1.0.0) and `compare`. The current layout is kept in
  `localStorage` (`pbrgen.layout`). Saved layouts are files `<library>/layouts/<name>.json`:
  `{"format": "pbrgen-layout", "version": 1, "name", "layout"}`. Import and export go through any folder.
  `checkLayout` refuses unknown panels, a newer version or a broken tree, and the current layout is kept.
- **Narrow panels**: toolbars and forms use container queries (290 px, 430 px), so they reflow by the width of
  their panel, not of the window.
- **Strings**: every label is in `web/i18n.js` in pt and en; `tests/test_layout_js.py` fails on a missing key.

## URL options added in PBrokkR 1.0.0

`?layout=default|classic|compare`, `?show=<panel>[,<panel>]` (bring panels to the front), `?cmd=<command id>` (run a
command after the first preview). Used by `scripts/app_screenshots.py`.

## Tests

`tests/js/check_layout.mjs` (run by `tests/test_layout_js.py`): resize cascade, docking, edge docking, drop
targets, layout validation. `scripts/ui_smoke.py`: menu, palette, layout presets, a border dragged with the real
mouse, a tab docked on the left edge, a layout saved by name.
