---
type: Reference
title: Input precision, 8-bit height warning and output manifest
description: 16-bit colour PNG inputs keep their precision, 8-bit heights warn with a dequantize-blur suggestion, every export writes a manifest and notes the normal convention.
tags: [change, okf, io, png16, warnings, manifest, normal-convention]
---

# Input precision, 8-bit height warning and output manifest

Round 3, step 1 of the PBR generator work for Driver2Driving. Lessons carried over from the Arcade Weather Physics
foam work: 8-bit heights draw contour lines once lit; the normal convention and the colour space of every map must
be stated, not assumed.

## Summary

- **16-bit colour inputs.** Pillow 13 opens 16-bit RGB / RGBA / grey + alpha PNGs as 8-bit (raw mode `RGB;16B`
  decoded into `RGB`). `pbrgen/png16.py` decodes them with zlib + numpy and `io.load_image` routes them there
  (grey + alpha returns the grey, as 8-bit `LA` did). 16-bit grey keeps its Pillow path (`I;16`, already exact).
  The module also writes 16-bit PNGs of 1 to 4 channels (tests now; a future `color_bits`, roadmap
  `color-png-16bit`).
- **8-bit height warning** (`pbrgen/diagnostics.py`): `height_8bit` with level count, terrace spacing and a
  suggested `height_dequantize_blur`. On the CLI's stderr, in `run_array(..., warnings=[])` /
  `run(..., warnings=[])`, in `/api/run` and `/api/export` (`"warnings"`), and in the app as a viewport badge plus a
  box with "Apply suggestion".
- **`height_dequantize_blur`** (new, default 0): Gaussian blur of the raw height, in px at `reference_size`, before
  the height chain. Not part of the stage-cache keys: it is applied after the cached estimate.
- **Manifest**: `<prefix>_manifest.json` (`pbrgen/manifest.py`) per export: map, file, channels, bit depth, colour
  space, normal convention and green direction. `<prefix>_params.json` gains an `"$output"` block (profile, normal
  convention, manifest name); `params.strip_meta` drops `$` keys in every preset reader, so the file is still a
  preset.
- **`normal_suffix_convention`** (new, default off): `<prefix>_Normal_GL.png` / `_Normal_DX.png`.
- `pipeline.export` (maps + manifest + params JSON) is the one write path of the CLI and the server.
- **`foam_mat` stays `seam_mode = none`**: the reason (the source already tiles; the in-Unity A/B showed no visible
  difference) is written in `presets/README.md`.

## Decisions

- "Effectively 8-bit" is measured, not read from the file: at most 256 distinct values of the height source channel
  on a 16-bit grid. It works the same for the CLI (a file) and the server (an in-memory upload), and catches an
  8-bit image saved as 16-bit. A coloured 8-bit input read through `luma` has more levels and does not warn.
- Only `input_kind = height` warns: photo heights are sums of blurred bands and normal-map heights are integrals;
  neither has steps.
- The suggestion is half a terrace (mean distance between level changes along rows and columns), clamped to 1..4
  source pixels, scaled by any upscale from `resize`, in px at `reference_size`. Small images therefore get large
  values in reference units (8.0 for a 128 px image): that is still 1 real pixel.
- The quantisation count is cached per upload and `input_channel` but not listed in `cached_stages`, so the UI and
  its tests see the same stage list as before.

## Tests

- `tests/test_precision_and_manifest.py` (new, 15 tests): 16-bit grey and RGB / RGBA load exactly; the decoder
  undoes all five filter types for 1..4 channels (a test encoder writes every filter); grey + alpha; a 16-bit normal
  input runs; the warning fires for 8-bit heights, stays quiet for float / treated / slope-free / photo runs, and is
  printed by the CLI; `height_dequantize_blur` halves the quantisation error of the normal; the manifest describes
  every file with the right colour space; `$output` notes, and the file still loads as a preset; normal suffixes.
- `tests/test_server.py::test_run_and_export_report_the_8bit_warning` (new). The byte-parity test now also covers
  the manifest.

## Issues / tasks

| Id | URL |
| --- | --- |
| round 3, step 1 | owner-approved plan in the Driver2Driving project thread (2026-12-01) |

## Affected repositories

- `SimStm/PBRGenerator`

## Product docs touched

- `knowledge/product/pipeline-and-maps.md` (inputs, height chain, 8-bit warning, outputs)
- `knowledge/product/testing.md`
