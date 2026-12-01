---
type: Reference
title: Tone and slope maps, physical scale, two-channel pack, EXR heights
description: New tone and slope maps from the AWP foam lessons, physical tile size and height range, an RG pack for BC5, and one-channel OpenEXR heights (default for Godot).
tags: [change, okf, maps, tone, slope, physical-scale, exr, godot, bc5]
---

# Tone and slope maps, physical scale, two-channel pack, EXR heights

Round 3, step 4. Lessons from the AWP foam mat: the detail texture's tone channel (band-limited brightness), and
"a shader must not take screen derivatives of a bilinear height" (the v5 8-bit baked slope drew terraces; the rope
field ships a 16-bit RGBA slope instead).

## Summary

- **Tone** (`tone_enabled`, `tone_height_weight`, `tone_band_weight`, `tone_grain_weight`; `derive.tone_map`): the
  AWP recipe (`make_foam_mat_height.py` step 6) with its sigmas (40, 24, 2 px at reference). Correlation **0.996**
  with `AWPFoamMatDetail` G from the same photo (`photo_foam_topdown`). Computed also when a pack source names
  `tone`; written only with `tone_enabled`.
- **Slope** (`slope_enabled`, `slope_scale`, `slope_pack_height`): `derive.slopes` (dH/dx, dH/dv per tile; metres
  per metre when physical), `derive.slope_map` (0.5 + 0.5 s / scale), 16-bit RGB; `<prefix>_SlopeHeight.png` 16-bit
  RGBA with the height in B and A. Manifest: `slope_scale`, `decode`, `slope_units`, import hint (never 8-bit).
- **Physical scale** (`tile_size_m`, `height_range_m`): `Params.effective_normal_strength` replaces
  `normal_strength`; manifest block `physical_scale`. In the app's Simple mode: "Tamanho do tile (m)" / "Altura
  máxima (m)" with the derived strength shown below.
- **Two-channel pack** (`pack_channels = rg`): R and G only, B = 0, no alpha; manifest says BC5.
- **EXR** (`height_format = png | exr_float | exr_half`; `pbrgen/exr.py`): one channel R, scanline, ZIP (OpenEXR's
  byte split + delta predictor + zlib; raw when it does not shrink), or none. The `godot` profile writes
  `<name>_height.exr` (float). In the export step a "Height format" select.
- `io.save_png(..., bits=16)` writes 16-bit colour through `png16.write_png16`.

## Decisions

- Channel name "R" for the EXR: Unity (OpenEXR RgbaInputFile) and Godot (tinyexr, R -> RF) read it as the red /
  single channel. FFmpeg's EXR decoder refuses an R-only file ("not yet implemented"); ImageMagick reads it.
- Float by default for EXR: half has an 11-bit mantissa, coarser than a 16-bit PNG on [0.5, 1].
- Slope units without a physical scale are "height units per tile" (resolution independent, like the AWP rope
  field's "z per tile"); with it, metres per metre. The automatic scale is the largest slope rounded up to two
  significant figures (`derive.nice_ceiling`); the manifest recomputes it from the height (same result).
- The physical scale overrides `normal_strength` and so the relief-depth macro's effect on the normal; the Simple
  mode note says the strength is derived.
- Engine profiles do not write tone or slope (their material slots have no place for them); standalone does.

## Tests

`tests/test_maps_and_scale.py` (new, 6): EXR float / half, ZIP / none round trip on a non-square image, header
(magic, version 2, one channel R with the right type, dataWindow = displayWindow, compression, the other required
attributes); height_format exr_half and the Godot EXR; tone in [0, 1], tileable, nothing left after a 32 px blur;
slope decodes to the analytic slope of a sine within 1 %, scale 1.6, 16-bit on disk, SlopeHeight B = A = height;
physical scale: strength 51.2 for 5 cm on 1 m, half as steep on 2 m, equal to the plain normal at the derived
strength, `normal_strength` ignored, metres-per-metre slope; RG pack with AO + tone, B = 0, BC5 in the manifest.
`tests/test_profiles.py` updated for the Godot EXR. Total: 104 tests. Outside the suite: ImageMagick read the float
and half ZIP files back (max error 7.6e-6 and 2.5e-4, its 16-bit output).

## Validation

`scripts/validate_round3_maps.py`: `Captures/pbrgen/round3/maps_foam_tone_slope.jpg` (height, tone, AWP tone,
slope R / G, lit 2x2 with albedo x tone) and `maps_rock_physical_1m_vs_4m.jpg` (5 cm of relief on 1 m vs 4 m:
strength 51.2 vs 12.8). `validate_round3_profiles.py` re-run (Godot sheet now reads the EXR).

## Issues / tasks

| Id | URL |
| --- | --- |
| round 3, step 4 | coordinator brief approved by the owner in the Driver2Driving project thread (2026-12-01) |

## Affected repositories

- `SimStm/PBRGenerator` (AWP files were only read)

## Product docs touched

- `knowledge/product/pipeline-and-maps.md`, `export-profiles.md`, `web-app.md`, `testing.md`;
  `knowledge/rules/height-is-master.md` (tone reads the seamless source, like the albedo)
