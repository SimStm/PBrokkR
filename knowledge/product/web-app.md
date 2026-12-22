---
type: Concept
title: Web app
description: The local browser UI: steps, modes, viewer, URL state.
tags: [product, web, ui]
---

# Web app

`pbrgen serve [--port 8765] [--open]`. Files: `web/index.html`, `app.js` (state, steps, API calls, URL),
`advanced.js` (parameter groups, help popovers, search), `viewer.js` (three.js scene), `macros.js` (mirror of
`pbrgen/macros.py`), `i18n.js` (pt / en strings), `style.css`.

## Steps (left panel)

1. **Input**: drop or pick an image; three kind cards (photo, height map, normal map) with the guess marked
   "detected"; a starting preset.
2. **Adjust**: **Simple** mode (eight macros: relief depth, detail scale, smooth, AO amount, roughness, crevices
   (photo only), seamless, invert; each shows the maps it affects and "see in advanced"; under them "Tile size
   (m)" and "Max height (m)", the physical scale, with the derived normal strength) or **Advanced** mode
   (all parameters by group, help popover, search in both languages, groups hidden when they do not apply to
   the input kind, changed values highlighted, reset per parameter / group / all).
3. **Export**: engine / target (`export_profile`, options and pt / en summaries from `/api/profiles`), normal
   convention, maps to write, size, height bits, prefix, the files the export will write (`files` of the last
   `/api/run`), save as preset, equivalent CLI. An engine profile locks convention, maps and height bits.

## Viewer

Mesh (plane, sphere, cube, cylinder), tiling 1x-4x, displacement, normal scale, wireframe; light direction,
sun height, intensity, environment, exposure (Shift + drag moves the light); which maps the material uses and
the preview resolution (256-2048). The scene background follows the theme. DirectX normals are flipped for display, with a note.

The maps panel has a "Mapas do pipeline / Arquivos do perfil" switch: the profile view asks `/api/run` for
`profile_files` (the files `profiles.outputs` would write, at preview size, RGBA shown as RGB) and lists them by
file name.

Input warnings from `/api/run` (`pbrgen/diagnostics.py`, e.g. an 8-bit height) show as a badge on the viewport
and a box above the error line in the maps panel, with the text in the UI language (`warn.<code>` in `i18n.js`)
and an "Apply suggestion" button that sets the suggested parameters as overrides.

## URL state

`?upload=<id>&preset=<name>&mode=simple|advanced&lang=pt|en&profile=<export profile>&m_<macro>=<v>&help=<param>&q=<search>`
`&panel=mesh|light|display&mesh=sphere&tiling=2&az=150&el=30&layout=default|classic|compare&show=<panels>&cmd=<command>`.

## Layout

Since PBrokkR 1.0.0 the window is a dock of panels with a menu bar and a command palette: see
[`desktop-shell.md`](./desktop-shell.md); materials and the Library panel: [`library.md`](./library.md). The
arrangement before PBrokkR 1.0.0 is the built-in `classic` layout.

No horizontal scroll at 1280 px; below 1100 px the maps panel moves under the viewport.
