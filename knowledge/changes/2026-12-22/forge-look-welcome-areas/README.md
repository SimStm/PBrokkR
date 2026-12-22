---
type: Change
title: Forge look, areas, light theme, welcome window and automatic draft
description: PBrokkR takes the look and the start of the other Forge apps - shared sizes, three areas, a light theme, notices, Preferences in tabs, a welcome window and a draft that keeps the opened image.
tags: [ui, shell, theme, areas, welcome, draft, interop]
---

# Forge look, areas, light theme, welcome window and automatic draft

**Date:** 2026-12-22 · **Origin:** owner request (keep YmirLand's style and repeat it in the boilerplate and PBrokkR).
No issue number. **Repositories:** `forge-boilerplate` (same bundle name, the reference) and PBrokkR.

## Decisions (owner, 2026-12-22)

- Areas: **Material** (input and adjust, 3D, maps), **Library** (materials first, 3D beside them), **Export** (options,
  3D, files written).
- The light theme goes in now.

## What changed

| Part | Files |
| --- | --- |
| Tokens (sizes, two palettes), rounded panels with gaps, sentence-case titles | `web/style.css`, `web/look.js`, `web/index.html` |
| Areas with one dock layout each, keys `1` `2` `3` | `web/layout.js`, `web/workspace.js`, `web/shell.js` |
| Notices; the current error is a card that stays | `web/toast.js`, `web/app.js` |
| Preferences in tabs, Forge apps included | `web/preferences.js`, `GET/POST /api/apps` |
| Welcome window | `web/welcome.js` |
| "Unsaved" mark and automatic draft | `web/app.js`, `GET/POST /api/draft`, `pbrgen/library.py` |
| Opened images survive a restart | `AppState._restore_upload` in `pbrgen/server.py` |

## Choices worth knowing

- The page is vanilla JS, so this is an adaptation of the boilerplate, not shared code.
- An area is a dock layout, not a page: nothing is rebuilt when it changes. The layout stored before the areas becomes the
  Material area's.
- What an address opens is the starting point, not an edit, so a reload never replaces the draft.
- Opening another material keeps the draft until something new is edited: a wrong click loses nothing.
- The built-in layout `default` is now labelled "Complete"; its id is unchanged.

## Checks

`python -m pytest -q tests`, `node tests/js/check_layout.mjs`, `scripts/ui_smoke.py` (30 checks),
`scripts/app_screenshots.py --docs` (its empty-viewport check now looks at the right place in the Library area), docs
`npm run build:forge`. All passed on 2026-12-22.
