---
type: Reference
title: User library, materials and settings
description: The library folder (materials by category, exports, layouts, thumbnails, cache), the settings file, the material file and the routes that serve them.
tags: [product, library, materials, settings, server]
---

# User library, materials and settings

`pbrgen/library.py` (standard library only).

```text
<library>/                      default <Documents>/PBrokkR
  materials/<category>/<name>.json        a saved material
  materials/<category>/<name>_source.<ext>   copy of its input image
  exports/<prefix>/             default export folder
  layouts/<name>.json           saved window layouts
  thumbnails/                   one PNG per material and per bundled example
  .cache/session/               images opened in the app (found again by their id after a restart)
  .cache/draft.json             the automatic draft of unsaved work
  .cache/exports/               what the last export of each prefix wrote (freshness)
```

- **Which folder**: `pbrgen serve --library DIR` (fixed for that session) > the saved setting > `<Documents>/PBrokkR`.
  The setting is in `settings.json` under `PBROKKR_CONFIG_DIR`, else the per-user configuration folder
  (`%APPDATA%\PBrokkR`, `~/Library/Application Support/PBrokkR`, `~/.config/pbrokkr`). Changing the folder does
  not move files.
- **Material file**: a preset (flat `Params` dict) plus a `"$material"` note (name, category, source file name,
  generator). It never holds an absolute path, so a material folder can be copied anywhere. `strip_meta` drops the
  note, so a material is accepted wherever a preset is (`-p`, MCP `material`).
- **Categories** are sub-folders of `materials/`; any safe name is accepted, and the app suggests a fixed list plus
  the folders that exist.
- **Examples**: the bundled `presets/` are listed read-only; saving one writes a copy into the library.
- **Thumbnails** (`pbrgen/thumbnail.py`): rendered by the pipeline at save time; `/api/thumb` rebuilds one that is
  missing or older than its material.
- **Export freshness**: `POST /api/export/status` compares the parameters, input and folder with the record of the
  last export; the app disables the export button while they match.

- **Opened images** are named `<stem>_<id[:8]>.<ext>` and the id is the SHA-1 prefix of the bytes. After a restart
  `AppState.upload` looks for the file and checks its hash (`_restore_upload`), so an old `?upload=<id>` address and a
  draft keep their image. Nothing prunes the folder yet.
- **Draft** (`{"format": "pbrgen-draft", "version": 1, "saved", "name", "project", "document"}`): one per library, the
  last window that edited wins. The server treats `document` as opaque; the page filters unknown parameters when it
  brings one back. A broken or newer file counts as no draft.
- **Forge apps linked by hand** are the `apps` key of `settings.json`: `{"<slug>": "<folder>"}`.

## Routes

`GET/POST /api/settings`, `GET /api/browse`, `POST /api/reveal`, `GET /api/library`, `POST /api/materials/save`,
`POST /api/materials/open`, `GET /api/thumb`, `POST /api/open-image`, `GET/POST /api/layouts`,
`POST /api/layouts/delete|rename|export|import`, `POST /api/export/status`, `GET /api/draft[?doc=1]`,
`POST /api/draft {document, name, project} | {clear: true}`, `GET /api/apps[?probe=1]`, `POST /api/apps {link} | {unlink}`.

`POST /api/presets/<name>` was removed: the app saves materials, not presets. `pbrgen preset new` still writes
`presets/`.

## Tests

`tests/test_library.py` (always with a temporary library and configuration folder; never the user's Documents).
