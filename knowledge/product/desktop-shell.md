---
type: Reference
title: Desktop shell and dock layout
description: The Forge look (sizes, themes), areas, menu bar, palette, shortcuts, dockable panels, notices, preferences and the welcome window of the web app.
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
| `web/look.js` | Theme (dark, light, system) and density, as `html[data-theme]` / `html[data-density]`; `index.html` applies the stored choice before the first paint |
| `web/toast.js` | Notices at the bottom right (info, ok, warn, error; title, detail, action) |
| `web/welcome.js` | The welcome window |
| `web/preferences.js` | Preferences in tabs: General, Library, Forge apps, Panels |
| `web/api.js` | `fetch` helpers for the JSON API |

## Look

PBrokkR follows the look of the Forge apps (the `forge-boilerplate` repository is the reference; this page is vanilla
JS, so it is an adaptation, not a copy). `web/style.css` starts with the tokens: one set of sizes for the whole shell
(`--bar`, `--tab`, `--status`, `--gap`, `--ctl`, `--row`, `--pad`; compact density shrinks them) and two palettes. New
rules use the tokens, never a literal colour: `scripts/ui_smoke.py` checks that every text colour keeps a contrast of
4.5 on a panel in both themes. The blue highlight and the violet of the simple-mode controls are PBrokkR's own.

## Behaviour

- **Areas** (`AREAS`, `AREA_LAYOUT` in `web/layout.js`): Material (input and adjust, 3D, maps), Library (materials, 3D)
  and Export (options, 3D, log). An area is a dock layout, not another page: the material and the selection are the
  same in all of them. Title bar, View menu, keys `1` `2` `3` (ignored while typing). The current area is
  `localStorage` `pbrgen.area`; the layouts of all areas are `pbrgen.layouts` (the older `pbrgen.layout` is still read
  for the Material area). `revealPanel` goes to a panel's home area when the open one does not have it.
- **Welcome window**: open an image, start without one, continue the last material (`pbrgen.last`), recover the draft;
  recent materials and examples. Shown at the start of a plain visit (`welcomeAtStart`), turned off in the window or in
  Preferences, reopened by **File > Welcome window**.
- **Unsaved work and draft**: `snapshotKey` (effective parameters + image id) is compared with the one on disk; the
  title bar says "unsaved". Four seconds after an edit the document goes to `POST /api/draft`
  ([`library.md`](./library.md)); saving clears it. After a reload a notice offers it.
- **Notices**: something done is a passing notice (`toast`); the page's current error is the `#error` card, which stays
  until the error is gone.
- **Preferences > Forge apps** lists what `pbrgen/interop.py` finds, links a folder by hand and checks versions.
- **Commands** are the one list behind the menus, the palette (`Ctrl+K`) and the shortcuts; a command that is not
  possible now is shown disabled in all three.
- **Borders**: dragging a border takes space from the neighbour first, then from the next block, down to a minimum
  of 8 % each (`resizeAt`).
- **Docking**: a tab dropped on a tab bar joins that group at the pointed position; on a side of a group it splits
  that group; on the edge of the window it takes that whole side (25 % of a row, 30 % of a column,
  `dockPanelAtEdge`). The highlighted area and the ghost follow the real pointer.
- **Layouts**: built-in `default` ("Complete": every panel in one screen), `classic` (the arrangement before PBrokkR
  1.0.0) and `compare`; each applies to the open area. "Reset this area's panels" goes back to `AREA_LAYOUT`. Saved layouts are files `<library>/layouts/<name>.json`:
  `{"format": "pbrgen-layout", "version": 1, "name", "layout"}`. Import and export go through any folder.
  `checkLayout` refuses unknown panels, a newer version or a broken tree, and the current layout is kept.
- **Narrow panels**: toolbars and forms use container queries (290 px, 430 px), so they reflow by the width of
  their panel, not of the window.
- **Strings**: every label is in `web/i18n.js` in pt and en; `tests/test_layout_js.py` fails on a missing key.

## URL options added in PBrokkR 1.0.0

`?area=material|library|export`, `?theme=dark|light|system` (this visit only), `?welcome=1` (or `0`),
`?layout=default|classic|compare` (Material area), `?show=<panel>[,<panel>]` (bring panels to the front), `?cmd=<command id>` (run a
command after the first preview). An address with any of these but `theme` opens without the welcome window. Used by `scripts/app_screenshots.py`.

## Tests

`tests/js/check_layout.mjs` (run by `tests/test_layout_js.py`): resize cascade, docking, edge docking, drop
targets, layout validation. `scripts/ui_smoke.py`: menu, palette, layout presets, a border dragged with the real
mouse, a tab docked on the left edge, a layout saved by name, areas and their keys, the light theme, Preferences, the
draft (image included, after the server forgot its uploads) and the welcome window.
