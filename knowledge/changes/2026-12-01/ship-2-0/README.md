---
type: Reference
title: Polish and ship 2.0.0
description: Pipeline / profile thumbnail switch, README screenshots of the new UI, smoke test coverage of the round 3 UI, version 2.0.0, docs and roadmap status.
tags: [change, okf, release, ui, docs]
---

# Polish and ship 2.0.0

Round 3, step 6 (final).

## Summary

- **Profile files in the thumbnails**: "Mapas do pipeline / Arquivos do perfil" in the maps panel; `/api/run` with
  `"profile_files": true` returns `{file: data URL}` built by `profiles.outputs` at preview size (RGBA as RGB). The
  zoom shows the selected file.
- **Screenshots**: `scripts/app_screenshots.py` takes procedural cases (no upload), a window size and a crop per
  case, the `?profile=` option, and `--docs` to rewrite `docs/images/` under 300 KB each: the three existing images
  (now with the procedural card in step 1) plus `app_procedural_card.jpg` and `app_export_profiles.jpg`.
- **UI smoke**: 18 checks (new: pipeline / profile thumbnail switch; procedural card generates without an upload and
  a new seed changes the height).
- **Version 2.0.0** (`pbrgen/__init__.py`, the manifest's `generator`), CHANGELOG section `[2.0.0] - 2026-12-01`.
- **Knowledge**: rule `procedural.md`; roadmap item `procedural-layer-params` (pending, priority 8) and the README
  "Known limitations" line for it; `export-profiles` stays in recheck-in-future (engine imports not checked).
  No roadmap item was finished by round 3 (`color-png-16bit` is partly done: reading and the 16-bit writer exist,
  the `color_bits` option does not).

## Tests

`python -m pytest -q tests`: 124 passed. `scripts/ui_smoke.py`: 18/18.

## Validation

`Captures/pbrgen/round3/ui_procedural_card_pt.jpg`, `ui_export_profile_pt.jpg`, plus the per-generator sheets of
step 5 (`procedural_proc_*.jpg`).

## Issues / tasks

| Id | URL |
| --- | --- |
| round 3, step 6 | coordinator brief approved by the owner in the Driver2Driving project thread (2026-12-01) |

## Affected repositories

- `SimStm/PBRGenerator`

## Product docs touched

- `knowledge/product/web-app.md`, `testing.md`; `knowledge/rules/procedural.md` (new)
