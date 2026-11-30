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
   (photo only), seamless, invert; each shows the maps it affects and "see in advanced") or **Advanced** mode
   (all parameters by group, help popover, search in both languages, groups hidden when they do not apply to
   the input kind, changed values highlighted, reset per parameter / group / all).
3. **Export**: normal convention, maps to write, size, height bits, prefix, save as preset, equivalent CLI.

## Viewer

Mesh (plane, sphere, cube, cylinder), tiling 1x-4x, displacement, normal scale, wireframe; light direction,
sun height, intensity, environment, exposure (Shift + drag moves the light); which maps the material uses and
the preview resolution (256-2048). DirectX normals are flipped for display, with a note.

## URL state

`?upload=<id>&preset=<name>&mode=simple|advanced&lang=pt|en&m_<macro>=<v>&help=<param>&q=<search>`
`&panel=mesh|light|display&mesh=sphere&tiling=2&az=150&el=30`.

## Layout

No horizontal scroll at 1280 px; below 1100 px the maps panel moves under the viewport.
