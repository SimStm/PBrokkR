---
type: Concept
title: Procedural heights
description: input_kind procedural - the bubbles, ropes and billows generators, layers, determinism and resolution independence.
tags: [product, procedural, bubbles, ropes, billows, foam]
---

# Procedural heights

`pbrgen/procedural/` makes a height without an input; `pipeline.run_array` caches it as the stage `procedural`
(key: every `proc_*` parameter, `resize`, `reference_size`) and then runs the usual height chain and derived maps.
No resize, seam pass or 8-bit warning applies. Size: `resize`, or 1024 when 0.

## Guarantees

- **Tileable by construction**: bubbles are drawn with wrap-around offsets (moving every bubble by half a tile equals
  `np.roll` by half: tested exactly); ropes and billows are spectra on the FFT grid of the tile.
- **Deterministic**: `numpy.random.default_rng([seed, stream])`, a fixed stream per generator / layer / octave.
- **Resolution independent**: sizes are px at `reference_size`, converted to tile units; noise is drawn once on a
  1024 x 1024 grid in the Fourier domain and cropped / zero-padded to the target size (`noise.white_spectrum`), so a
  seed gives the same pattern at 256, 512 or 2048 px (correlation > 0.9, tested). Detail finer than 1 px at 1024 is
  not generated.

## Generators

| Generator | Module | Recipe |
| --- | --- | --- |
| `bubbles` | `bubbles.py` | AWP `make_foam_bubbles.py`: radii from p(r) ~ r^-3 on [min, max] (inverse CDF), sorted large to small, dart throwing on the torus with a 3 x 3 cell grid, rejected when pressing deeper than `overlap * min(r)`; stop at `coverage` (sum of drawn areas x (1 - overlap / 2)). Drawn 1.22x larger, outline wobble 0.06 / 0.04 / 0.03 at 2 / 3 / 5 lobes, peak 0.75..1, max-composited. Profiles hemisphere / dome / flat. Coverage measured within 0.06 of the target at 0.4..0.9. |
| `ropes` | `ropes.py` | Spectrum: a band around `1 / wavelength` across the direction (width 0.35 f0) times a Gaussian of `length` along it; rotated to `direction` (CCW from +x, v up: the row frequency is negated). `jitter` blends three fields at -j, 0, +j with a softmax of three large-scale noises. `sharpness` mixes soft `0.5 + 0.18 z` and ridged `1 - abs(tanh(0.6 z))`. The structure tensor recovers the direction within 3 deg (tested within 5). |
| `billows` | `billows.py` | Octave i: a ring band around `lacunarity^i / scale` (width 0.5 f0), amplitude `persistence^i`, contributing `abs(n)` (billow noise: rounded tops, creases at zero crossings); the sum is shaped by `tanh(softness z)` and stretched to 0..1. Softness above ~1 turns tops into plateaus. |

## Layers

`proc_layers = "billows:add:1, ropes:multiply:0.35, bubbles:max:0.6"`: each layer is normalised to 0..1 and blended
onto the stack (`add`: acc + w L; `max`: max(acc, w L); `multiply`: acc (1 - w + w L)); the first starts the stack.
Layer i uses seed `proc_seed + i`. All layers share the `proc_*` parameters (one bubbles setting, one ropes setting,
one billows setting); per-layer parameter sets are not supported. `Params.validate` checks the syntax for procedural
runs.

## Front ends

- CLI: `pbrgen generate [INPUT]`: INPUT may be omitted when the resolved `input_kind` is procedural; the stem (and
  default prefix and folder) is `proc_<generator>` or `proc_mix` (`procedural.stem`).
- Server: `/api/run` and `/api/export` accept a missing `upload_id` for procedural params; one shared entry
  (`AppState.procedural`) holds their stage caches.
- UI: the "Gerar (procedural)" card hides the drop zone and shows the generator, the seed with "Sortear" (random
  0..9999), the generator's sliders (labels `proc.<key>` in `i18n.js`, the help as a tooltip) and the layers field.
  In advanced mode the Procedural group shows only for procedural input, and the Seam and input_* parameters hide.
  The `seamless` macro is not offered (the generators already tile).
