---
type: Reference
title: Procedural heights (bubbles, ropes, billows, layers)
description: input_kind procedural with three seeded, tileable, resolution-independent generators ported from the AWP foam scripts, layer mixes, CLI without input, API without upload and a UI card.
tags: [change, okf, procedural, bubbles, ropes, billows, foam]
---

# Procedural heights

Round 3, step 5.

## Summary

- `pbrgen/procedural/` (numpy only): `noise.py` (seeded white spectra on a fixed 1024 grid, cropped / padded per
  size), `bubbles.py` (port of AWP `make_foam_bubbles.py`), `ropes.py` (after `make_foam_rope_field.py`),
  `billows.py` (multi-scale billow noise, the AWP foam mat notes: rounded billows, tanh shaping), `__init__.py`
  (`generate`, `parse_layers`, `blend`, `stem`).
- 18 parameters (group Procedural): `proc_generator`, `proc_seed`, `proc_layers`, 5 per generator; `input_kind`
  gains `procedural`. Help in pt / en.
- Pipeline stage `procedural` (cached); CLI INPUT optional (`--kind procedural`, `procedural.stem` names the output);
  `/api/run` and `/api/export` without upload; UI card "Gerar (procedural)" with generator, seed + "Sortear",
  sliders and layers; the advanced panel shows the Procedural group only for that kind.
- Presets `proc_bubbles`, `proc_ropes`, `proc_billows`, `proc_foam_mix`.

## Decisions

- Billow brief source (`billow.py` / `billow2.py` in the project files) was not reachable from this PC, as the brief
  expected; the billows follow the AWP foam mat notes and classic billow noise. A first version summed
  `1 - abs(n)` (ridged: white veins) and looked wrong in the sheet; it now sums `abs(n)`, and the default softness
  is 0.5 (1.2 flattened the tops into plateaus).
- Bubble radii: inverse-cubic density (as the AWP script, from the Weta foam paper) instead of log-uniform; with
  largest-first placement a log-uniform draw filled the coverage with large bubbles only.
- Layers share one parameter set per generator (no per-layer parameters): keeps the schema flat (one JSON preset
  defines a run) and the UI simple. Noted as a limitation in `knowledge/product/procedural.md`.
- A single border line is a noisy sample of the seam ratio (interior lines of the same images spread 0.84..1.54);
  the test averages over six seeds and the bubbles also get an exact wrap test.

## Tests

`tests/test_procedural.py` (new, 20): same seed same height / other seed differs and resolution independence (per
generator); mean normal seam ratio over 6 seeds in 0.8..1.2; exact bubble wrap; coverage within 0.1 at 0.4 / 0.6 /
0.85 and more small than large bubbles; rope direction recovered by the structure tensor within 5 deg at 0, 30,
-60, 75; blend modes and layer parsing; CLI without INPUT (and byte-identical reproduction from the params JSON, and
exit 2 without INPUT for other kinds); API run and export without an upload. Total 124.

## Validation

`scripts/validate_round3_procedural.py`: `Captures/pbrgen/round3/procedural_proc_bubbles.jpg`, `_proc_ropes`,
`_proc_billows`, `_proc_foam_mix` (height, normal, AO, lit 2x2; generation 0.2 s bubbles, 0.8..1.3 s spectral at
1024).

## Issues / tasks

| Id | URL |
| --- | --- |
| round 3, step 5 | coordinator brief approved by the owner in the Driver2Driving project thread (2026-12-01) |

## Affected repositories

- `SimStm/PBRGenerator` (AWP scripts were only read)

## Product docs touched

- `knowledge/product/procedural.md` (new), `README.md`, `presets/README.md`
