---
type: Concept
title: Testing
description: How pbrgen is tested and what each check covers.
tags: [product, tests]
---

# Testing

| Check | Command | Covers |
| --- | --- | --- |
| Unit + integration | `python -m pytest -q tests` | core filters and maps (`test_core.py`), seamless / photo / normal input (`test_step2.py`), CLI parsing, exit codes and reproducibility (`test_cli.py`), the HTTP API, cache and byte-identical export vs CLI (`test_server.py`), macro parity Python/JS, neutral macros, help in both languages (`test_macros.py`), 16-bit PNG decoding, the 8-bit height warning, `height_dequantize_blur`, the manifest and `$output` notes (`test_precision_and_manifest.py`), export profiles: names, channel order, normal green sign, colour spaces, import notes, CLI `--profile`, `/api/profiles`, byte parity per profile (`test_profiles.py`), seam modes (normal seam ratio, half-offset correlation), tanh normalisation, low cut, flatten fit (`test_photo_height.py`), EXR round trip and header, tone, slope decode, physical scale, the RG pack (`test_maps_and_scale.py`), procedural determinism, tiling, coverage, rope orientation, layers, CLI without input, API without upload (`test_procedural.py`) |
| JS macro parity | run by `test_macros.py` through `node tests/js/check_macros.mjs` | skipped when Node is missing |
| UI smoke | `python scripts/ui_smoke.py` | headless Edge or Chrome over CDP: first preview, macros.js vs fixture in the browser, two simple controls, "see in advanced", search, help popover, an advanced slider, mesh switch, Shift + drag light, preset save, export, an engine profile (file list, locked convention, export), the pipeline / profile thumbnail switch, the procedural card (generates without upload, a new seed changes the height), no horizontal scroll at 1280 px, language switch, and the shell checks listed below (30 checks) |
| Screenshots | `python scripts/app_screenshots.py [--docs]` | refreshes the UI captures (Driver2Driving `Captures/pbrgen/ui_v2/`); `--docs` also rewrites the README images in `docs/images/` (each under 300 KB) |
| Validation sheets | `scripts/validate_step1.py`, `validate_step2.py`, `foam_compare.py`, `foam_variants.py`, `validate_round3_profiles.py` (rock photo through every export profile, one sheet per profile from the files on disk), `validate_round3_photo.py` (photo_rock before / after round 3, photo_foam_topdown vs the AWP bake), `validate_round3_maps.py` (tone and slope of the foam photo vs the AWP detail, physical normal at 1 m and 4 m), `validate_round3_procedural.py` (one sheet per procedural preset) | visual comparison sheets in `out/` |

The scripts that read Driver2Driving sample textures use `PBRGEN_D2D_ROOT` (default: sibling checkout
`../Driver2Driving/Driver2Driving`). The pytest suite needs no external files.

## Added in PBrokkR 1.0.0

- `tests/test_pack.py`, `tests/test_library.py`, `tests/test_mcp.py`, `tests/test_layout_js.py` (Node:
  `tests/js/check_layout.mjs`), `tests/test_docs.py` (generated reference pages, locale parity, images exist).
- `scripts/ui_smoke.py`: 30 checks, about two minutes (areas, light theme contrast, Preferences tabs, draft and welcome
  window, save dialog with category and thumbnail, export folder under the library, export
  button disabled when fresh, texture pack, menu, palette, layout presets, border drag, edge docking, saved layout).
- `scripts/docs_images.py`: comparison images for the docs site (no browser).
- **One browser at a time**: `ui_smoke.py` and `app_screenshots.py` share a lock file and kill the whole browser
  process tree when they finish (rule `browser-tests.md`).
- Tests never touch the user's real library: servers are made with `out_root` or `library` + `config_dir`.

## Known gaps

- The UI smoke test drives the main controls, not every one (roadmap `ui-smoke-coverage`).
