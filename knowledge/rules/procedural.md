---
type: Playbook
title: Procedural generators
description: Every procedural generator tiles by construction, is deterministic for its seed and gives the same pattern at every resolution.
tags: [agents, rules, procedural, tiling, determinism]
---

# Procedural generators

- Do keep every generator in `pbrgen/procedural/` tileable by construction: wrap-around drawing (offsets modulo the
  tile) or spectra on the FFT grid of the tile. No clamping at the borders.
- Do draw randomness only from `numpy.random.default_rng([seed, stream])` with a fixed stream per generator, layer
  or octave; the same parameters give the same bytes.
- Do express sizes in px at `reference_size` and convert them to tile units; draw noise through
  `procedural.noise.white_spectrum` (fixed 1024 grid), so the preview and the export show the same pattern.
- Do add tests for a new generator: determinism, resolution independence, mean seam ratio of the normal over seeds,
  and one property of its own (coverage, orientation...).
- Do not add a dependency (scipy, noise libraries) for a generator: numpy only.
- See also: `knowledge/product/procedural.md`.
