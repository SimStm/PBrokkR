---
type: Concept
title: pbrgen architecture
description: Core library, one pipeline, three front ends (CLI, local web app, Python API) and the JSON API.
tags: [product, architecture]
---

# PBrokkR (pbrgen) architecture

## Layers

```
core       io.py  filters.py  seamless.py  height_from_photo.py  derive.py  synthetic.py  sheet.py
schema     params.py (Params dataclass, GROUPS, RANGES, validate, describe)  param_help.py  macros.py
pipeline   pipeline.py: run_array(params, image, cache) -> {name: float32}, write_outputs(maps, dir, params)
front ends cli.py (python -m pbrgen, pbrgen.cmd, pbrgen.sh)   server.py + web/   the Python API
```

- **Core** is numpy + Pillow. Arrays are float32 in [0, 1], `(H, W)` or `(H, W, C)`. Every spatial filter
  wraps around (FFT in `filters.py`, `np.roll` in `derive.py`).
- **Schema**: one flat `Params` dataclass is a whole run. A preset JSON is a partial `Params` dict; unknown keys
  are an error. `describe()` merges defaults, docs, help, tips, choices, ranges and affected maps for the CLI
  and the web app.
- **Pipeline**: `run_array` does resize (centre square crop) -> seamless (source or height) -> height estimate
  (photo / normal) -> height chain -> derived maps -> pack -> albedo. An optional per-image `cache` dict keeps
  the resize, seamless and estimate stages while their parameters are unchanged, so moving a derive parameter
  only redoes the derived maps.
- **Front ends** never compute maps themselves.

## Parameter resolution

defaults <- preset (`-p`, a name in `presets/` or a JSON path) <- `--set` <- macros (`--macro`, simple mode)
<- `--set` again. `macros.effective_params` does this for both the CLI and the web app, so an explicit value
always wins over a macro, and macros see the final `input_kind`.

## Web server (`pbrgen/server.py`)

Standard-library `http.server`, bound to 127.0.0.1, single user. `AppState` holds the uploads (index in
memory, files in `<library>/.cache/session/`, or `out/app/session/` under a test `out_root`) and per-upload preview and export caches; one `threading.Lock`
serialises runs.

| Route | Does |
| --- | --- |
| `GET /api/params` | `params.describe()` |
| `GET /api/presets`, `GET /api/presets/<name>` | list / read presets |
| `POST /api/upload` | raw bytes + `X-Filename` -> id, size, channels, `guess_kind` |
| `GET /api/uploads/<id>` | info of an earlier upload of this server session |
| `GET /api/profiles` | `profiles.describe()`: export profiles with pt / en labels and summaries |
| `POST /api/run` | preview at `preview_size` -> maps as PNG data URLs, timings, seam metrics, input `warnings`, `files` (`pipeline.planned_files`) |
| `POST /api/export` | full resolution into `out/app/exports/<prefix>/` via `pipeline.export` (maps, manifest, params JSON), input `warnings` |

Library, materials, layouts, settings and export freshness routes: [`library.md`](./library.md).

Static files come from `web/`. three.js r170 is vendored in `web/vendor/three/` (MIT, LICENSE kept) so the app
works offline.

## Other front ends added in PBrokkR 1.0.0

- **MCP server** (`pbrgen/mcp_server.py`, `pbrgen mcp`): the same pipeline as tools for AI agents, see
  [`mcp-server.md`](./mcp-server.md).
- **Texture pack** (`pbrgen/pack.py`): an export-layer step of `pipeline.export`, see
  [`texture-pack.md`](./texture-pack.md).
- **Desktop shell** of the web app: [`desktop-shell.md`](./desktop-shell.md).

## Known / open questions

- Uploads are lost on restart (roadmap `persistent-uploads`).
- One run at a time (roadmap `concurrent-preview-and-export`).
